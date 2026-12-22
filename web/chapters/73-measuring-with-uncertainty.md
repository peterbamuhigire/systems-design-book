---
title: "Measuring with uncertainty"
description: "A gain of 0.008 in PR-AUC may be luck, and a two-week test may see nothing. Put an interval on a metric, size a test and catch peeking, with a lab."
chapter: 73
part: 7
needs: [67, 69, 71]
read_minutes: 60
lab_minutes: 60
updated: 2026-12-23
---

*Needs: Chapters [67](ch:67), [69](ch:69) and [71](ch:71). You will meet: bootstrap interval, paired comparison, statistical power, A/A test. Time: about 1 hour to read, 1 hour for the lab.*

![At an open-air market an old trader on a stool tosses a coin and watches it in the air. Two almost equal heaps of beans lie on a mat in front of him. A shopper with a basket watches the coin too.](../images/ch73-opening.svg)

**Opening picture.** The piles stand for the scores of two models. One looks slightly bigger, but with so small a gap, a coin would choose equally well.

## 73.1 The problem: A gain of 0.008 in PR-AUC may be luck, and a two-week test may see nothing

The team wants to replace the 3-epoch model with a 6-epoch one: its PR-AUC is 0.569 against 0.561. Then the product manager proposes an online test: half the customers on each model for two weeks. Both plans assume that the numbers mean more than they do. A test set with 103 frauds, and an experiment that sees seven frauds a day, carry a lot of luck. How much of a metric's movement is luck, and how long must a test run to see a real change?

## 73.2 Learning goals: Put an interval on a metric, size a test and catch peeking

By the end of this chapter you will be able to:

- put a bootstrap confidence interval on a metric, and on the difference between two models;
- say whether a test set can separate two models;
- compute how many frauds, and so how many days, an online test needs;
- run an A/A test and use the share it calls significant to check the set-up;
- explain why daily peeking at an experiment invents winners;
- compare a model's errors between two customer groups, with counts and intervals.

## 73.3 Core ideas: Bootstrap intervals, paired comparison, power and A/A tests

**Bootstrap interval.** Draw a new test set of the same size from the old one, with replacement; recompute the metric; repeat a few hundred times. The middle 95% of the values is a confidence interval. It shows roughly how much the metric would move on another test set from the same period.

Figure 73.1 draws the steps and the intervals for two models, each on its own. PR-AUC (no unit) runs across, and a bar's height is how many of the 200 resamples gave that value.

![The test set of 54,246 transactions is redrawn 200 times, with replacement, and PR-AUC is worked out on each new set. Below, two histograms of the 200 values, where a bar's height is how many values fell there. For 3 epochs the PR-AUC is 0.561 and the middle 95% runs from 0.468 to 0.644. For 6 epochs the PR-AUC is 0.569 and the middle 95% runs from 0.473 to 0.646. The two intervals overlap almost completely.](../images/ch73-figure-73-1.svg)

**Figure 73.1.** Resampling the transactions 200 times gives a spread of PR-AUC values, whose middle 95% is the interval. The dashed lines mark the PR-AUC of the test set itself. Source: lab ch73_fraud_measurement, `python -m labs.ch73_fraud_measurement.measure_lab`, default seed.

**Paired comparison.** Scoring two models on the same resample, so that they share the luck of the test set. The interval on the difference is then much narrower than the two separate intervals suggest.

**Statistical power.** The chance that a test detects an effect of a stated size when it is real. For fraud, the sample size is the number of frauds, not transactions. Detecting a catch rate of 90% against 85% needs about 680 frauds in each arm, if false alarms are held to 5% and the chance of detection is to be 80%. At seven frauds a day, that is months, not weeks.

**A/A test.** An experiment that gives both arms the same model, so that any "significant" difference is a false alarm; about 5% of such tests should show one.

*Peeking.* Checking every day and stopping at the first p below 0.05 gives the noise thirty chances to cross the line. Here p is the chance of a difference at least this large when the two arms are really the same.

*Takeaway.* Put an interval on every metric, compare models on the same resample, size tests by the number of frauds, and plan the looks so that peeking cannot invent a winner.

## 73.4 Worked example: The 6-epoch gain of 0.007 sits inside an interval that includes zero

The 3-epoch and 6-epoch models on days 30 to 44 (103 frauds), 200 bootstrap resamples, in Table 73.1:

**Table 73.1.** PR-AUC with 95% intervals for 3 and 6 epochs

|  | PR-AUC | 95% interval |
| --- | --- | --- |
| 3 epochs | 0.561 | 0.468 to 0.644 |
| 6 epochs | 0.569 | 0.473 to 0.646 |
| 6 minus 3, paired | +0.007 | -0.047 to +0.053 |

The difference is less than a twentieth of the width of either interval, and its own interval includes zero. The 6-epoch model is ahead on 65% of resamples: a little better than a coin.

*Steps to check the table.*

1. The 3-epoch interval is 0.644 − 0.468 = 0.176 wide.
2. The paired difference is +0.007, taken before rounding; the rounded scores, 0.569 − 0.561, would give 0.008.
3. Divide: 0.007 / 0.176 is about 0.04, under a twentieth (0.05) of the width.

*Try it with.* How wide is the paired interval, from -0.047 to +0.053? Is it narrower than 0.176, and does it include zero?

## 73.5 Trade-offs in practice: Offline or online, which metric, fixed or sequential, which unit

- *Offline or online.* Offline comparisons on long held-out periods use every fraud at once; online tests measure real effects (customer behaviour, latency) but see frauds slowly. Compare offline when the question is about ranking quality; choose online when the effect depends on customer behaviour or latency.
- *Metric choice.* Catch rate needs frauds; the false-alarm rate uses every honest transaction and reaches significance much faster, which makes it a good guardrail.
- *Fixed horizon or sequential.* A fixed horizon is simple; a sequential design allows early stopping with a stricter bar at each look. Choose a fixed horizon when nobody will look early; choose sequential when a bad model must be stopped quickly.
- *Unit of randomisation.* Splitting by customer avoids one customer seeing both models; then analyse by customer.

## 73.6 Common mistakes: Five ways to read noise as a result

- *Single numbers.* Report the interval, and for comparisons the paired interval.
- *Underpowered tests.* A two-week test of a small fraud improvement is mostly noise; work out the duration first.
- *Peeking.* Stopping at the first good-looking day multiplies false winners.
- *Counting transactions as independent* when customers were randomised.
- *No A/A test.* It is the cheapest check that the experiment machinery is honest.

## 73.7 The lab: Intervals, power and A/A tests

*Goal.* Put intervals on two models' PR-AUC and on their difference; work out how long an online test must run; run A/A tests with and without daily peeking; and compare false alarms between customer groups.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch73_fraud_measurement/measure_lab.py`. Part A uses the 3- and 6-epoch models (seed 0) on days 30 to 44. Part B assumes a catch rate of 85% for the current model. Part C trains on days 0 to 29, splits customers into two arms by a salted hash and compares the share of honest transactions flagged on days 30 to 59. Part D counts the 3-epoch model's errors by customer group at the threshold 0.030.

The paired bootstrap; each resample is a list of counts, so it needs one pass instead of a sort:

```python
def bootstrap(y, a, b=None, resamples=200, seed=73):
    """Resample transactions with replacement (as counts, so each resample
    costs one pass, not a sort). Returns the sorted PR-AUCs of `a`, or of
    a - b when `b` is given (both scored on the same resample)."""
    rng = random.Random(seed)
    n = len(y)
    oa = sorted(range(n), key=lambda i: -a[i])
    ob = sorted(range(n), key=lambda i: -b[i]) if b is not None else None
    out = []
    for _ in range(resamples):
        w = [0] * n
        for _ in range(n):
            w[rng.randrange(n)] += 1
        va = weighted_pr_auc(oa, y, w)
        out.append(va - weighted_pr_auc(ob, y, w) if b is not None else va)
    return sorted(out)
```

*Steps.*

1. Run `python -m labs.ch73_fraud_measurement.measure_lab`.
2. Part A: compare the two intervals with the paired interval on the difference.
3. Part B: read how many frauds and days the online test needs, and its power after 14, 30 and 90 days.
4. Part C: compare the share of A/A tests called significant once at the end and with daily peeking.
5. Part D: compare the false-alarm rates of busy, quiet and new customers, and the width of each interval.
6. Look for a bigger improvement with fewer A/A tests and resamples: `--lift 0.1 --salts 50 --resamples 100`.

*Results to expect.* Table 73.2 gives the results (from the lab, default seed).

**Table 73.2.** Lab results: intervals, power, A/A tests and customer groups

| Run | Result |
| --- | --- |
| Part A, 3 epochs | PR-AUC 0.561, interval 0.468 to 0.644 |
| Part A, 6 epochs | PR-AUC 0.569, interval 0.473 to 0.646 |
| Part A, 6 minus 3, paired | +0.007, interval -0.047 to +0.053; 6 epochs ahead in 65% of resamples |
| Part B, 85% against 90% | 683 frauds per arm, about 199 days; power 13% / 20% / 47% after 14 / 30 / 90 days |
| Part C, tested once after 30 days | 8.0% of 200 A/A tests significant |
| Part C, tested daily | 31.5% significant |
| Part D, honest transactions flagged | busy 233 of 46,794; quiet 32 of 5,007; new 20 of 2,294 |
| `--lift 0.1 --salts 50 --resamples 100` | 138 frauds per arm, about 41 days; power 40% / 68% / 99%; A/A 6.0% once, 38.0% with daily peeking |

The two models cannot be told apart on this test set. A two-week online test would detect a five-point improvement in catch rate only 13% of the time, and daily peeking turns 5% false alarms into about a third.

*One threshold, two groups.* An average can hide a group that is treated worse. A real team might compare rural agents with town agents. The lab has no districts, so Part D compares busy customers with quiet ones, who made fewer than 20 transactions on days 0 to 29:

```text
Part D: errors by customer group on days 30-44 (3 epochs, threshold 0.030)
  busy   2335 customers: 233 of 46,794 honest flagged, 0.50% (0.43% to 0.57%); caught 82 of 87
  quiet   660 customers:  32 of  5,007 honest flagged, 0.64% (0.42% to 0.90%); caught 15 of 16
  new     160 customers:  20 of  2,294 honest flagged, 0.87% (0.50% to 1.30%); caught 0 of 0
  quiet minus busy, false alarms: -0.08 to +0.41 percentage points
```

The interval on the gap includes zero, so these days do not show that quiet customers are treated worse, nor that they are treated equally.

The **base rate**, each group's own share of fraud, differs too: 0.32% for quiet customers and 0.19% for busy ones. Both groups have about 94% of their frauds caught, so in these counts an alarm on a quiet customer is right more often: 15 of 47, against 82 of 315. With only 47 alarms, that gap too could be luck. When base rates differ, an imperfect model cannot in general give both groups the same false-alarm rate, catch rate and precision. The team must say which error matters most; here it is the false alarm, which delays an honest customer.

New customers, who joined after day 0, are counted apart. Only 160 are new, so their interval is over five times as wide, and with no frauds they have no catch rate. They also have the highest false-alarm rate: their gap to busy customers runs from about 0.0 to +0.8 percentage points, so look at them first. The team's next step is to collect more days, read the false alarms on new and quiet customers and print these lines for every release.

*When your result differs.* The bootstrap uses `seed=73` and the models use seed 0, so Table 73.2 must match exactly. If it differs, check that `resamples` is still 200 and that you left `--lift`, `--salts`, `--quiet` and `--resamples` at their defaults; only the last row changes them. Part D always uses 1,000 resamples.

*Limits of the lab.* Only 103 generated frauds stand behind each interval, and the 85% catch rate in Part B is an assumption. Part A redraws transactions, although one customer's payments are alike, so its intervals are too narrow. Redrawing customers gives about 0.43 to 0.68 for the 3-epoch model (`solutions/ch73_fraud_measurement/extensions.py`), and the interval on the difference still includes zero. Part D redraws customers. Part D leaves out the mule accounts. The lab has no real customers, no seasonal swings and no operations team that can stop a test.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say why the paired interval is narrower than the two separate ones.
- [ ] I can say why power depends on frauds, not transactions.
- [ ] I can say why the once-at-the-end A/A rate is 8.0% rather than 5%.

## 73.8 Exercises and review questions: Recall the method, measure the width, extend the lab

The answers are under Chapter 73 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. How do you compute a bootstrap confidence interval for PR-AUC?
2. Why compare two models with a paired bootstrap?
3. What is power, and what limits it in a fraud experiment?

*Apply*

4. In Table 73.1 the 3-epoch interval runs from 0.468 to 0.644 and the paired difference is +0.007. How wide is the interval, and what fraction of that width is the difference?

*Extend the lab*

5. Put a paired interval on [Chapter 71](ch:71)'s promotion: seed 10 against seed 0 on days 30 to 37.
6. Run an A/A test per customer instead of per transaction. What share is significant, and what does it say about the set-up?
7. Look every day but require p below 0.05/30 at each look. What share of A/A tests is significant now?

*Diagnose*

8. A team runs a two-week test, sees the new model catch 2 more frauds than the old one among 40 in all, and declares it better. Find the error.

*Interview question*

9. "Product wants a two-week A/B test of the new fraud model. How do you design it, and what would you tell them about what it can show?"

*Check two groups*

10. Run the lab with `--quiet 15`, so that a quiet customer is one with fewer than 15 transactions. How do the gap in false alarms and its interval change, and what would you tell a manager who says the wider gap proves the model is unfair?

*Write your own*

11. Write ten measurements of your own, such as minutes waited for a bus, on ten slips of paper. Draw a slip and put it back, ten times, and note the mean. Repeat twenty times. Drop the lowest and highest means and report the interval. Would it support changing your route?

## 73.9 Design record: A decision record for measuring a model change

Table 73.3 turns down the two-week test, because 683 frauds in each arm take about 199 days to arrive. Put your own frauds a day, and the smallest gain worth having, into the Appendix A template before anyone proposes a length for a test.

**Table 73.3.** Decision record for measuring a model change

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Reporting | Every metric with a bootstrap interval, and a paired interval for a comparison | The paired interval for 6 minus 3 epochs ran from -0.047 to +0.053, so the gain of 0.007 was not shown (from the lab) | A longer test period gives more frauds |
| Online test size | Size by frauds per arm, and use false alarms and latency as guardrails | Detecting 90% against 85% needs 683 frauds per arm, about 199 days; power after 14 days is 13% (from the lab) | The expected gain is larger, as with 95% against 85% (about 41 days) |
| Unit of analysis | Randomise and analyse by customer | Per transaction, 8.0% of A/A tests were significant; per customer, 3.5% (from the lab and the answer-key extensions) | One customer can be split across arms |
| Looks at the data | Fix the looks in advance and correct each one | Daily looks at p below 0.05 gave 31.5% false alarms; p below 0.05/30 gave 1.5% (from the lab and the answer-key extensions) | A planned sequential design replaces the correction |

## 73.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Real experiment platforms assign customers by a salted hash, log the assignment, and compute intervals for every metric by default. Fraud is rare, so most teams run models in shadow mode first, scoring live traffic without acting, and compare offline over a long period before any online test. Agree the decision rule and the stopping rule before the test starts, and record them with the result.

*Review checklist.*

- Does every reported metric have an interval, and every comparison a paired interval?
- Was the number of frauds, and so the duration, worked out before the test?
- Are customers randomised and analysed as the unit?
- Has an A/A test shown that the set-up is honest?
- Are the looks fixed in advance, with the error rate corrected for them?
- Do guardrail metrics, such as false alarms and latency, run alongside the fraud metric?
- Are false alarms reported by customer group, with counts?

*Failure stories.* The lab ran 200 A/A tests, with the same model in both arms. Stopping at the first p below 0.05 in daily looks called 31.5% of them significant, against the 5% expected (from the lab, default seed).

*Last checked.* December 2026. The authors, title, publisher and year of the book on the bootstrap were checked, and so was the subject of chapter 19 of the book on experiments.

*Further reading.* Bradley Efron and Robert J. Tibshirani, *An Introduction to the Bootstrap*, Chapman and Hall, 1993. Ron Kohavi, Diane Tang and Ya Xu, *Trustworthy Online Controlled Experiments*, Cambridge University Press, 2020, chapter 19 (the A/A test).

## 73.11 Summary: Report intervals, size tests by frauds and plan the looks

- Report every metric with an interval; compare models with a paired interval.
- Size experiments by the number of frauds they will see; use false alarms and latency as faster guardrails.
- Randomise and analyse by customer, run an A/A test, and decide in advance when to look.
