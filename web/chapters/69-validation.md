---
title: "Validation"
description: "Every estimate made from the past was about 0.2 too high. Estimate future performance and know what the estimate cannot see, then test it in a lab."
chapter: 69
part: 7
needs: [67, 68]
read_minutes: 60
lab_minutes: 60
updated: 2026-12-23
---

*Needs: Chapters [67](ch:67) and [68](ch:68). You will meet: walk-forward validation, group split. Time: about 1 hour to read, 1 hour for the lab.*

![A schoolgirl sits on a veranda bench reading an old question paper from a pile beside her. Through the wide doorway, a paper with a different pattern lies on the front desk of an exam room, and a teacher lays out more.](../images/ch69-opening.svg)

**Opening picture.** She can answer every old paper. The paper waiting on the desk asks something new, so her practice marks promise too much.

## 69.1 The problem: Every estimate made from the past was about 0.2 too high

Before the fraud model goes live, the team must say how well it will work next month. The usual answer, split the data at random into training and test sets and report the test score, assumes next month looks like a random sample of last month. In fraud it does not: criminals change tactics, and the same victims and mule accounts appear on both sides of a random split.

On day 45 the gangs change their habits. How far can a score from the days before be trusted for the days after?

## 69.2 Learning goals: Estimate future performance and know what the estimate cannot see

By the end of this chapter you will be able to:

- split by time, by customer and at random, and say what each assumes;
- run walk-forward validation and read the spread of results;
- explain why no split predicts a change in fraud tactics;
- judge how much one window's score can move by chance;
- decide whether a shorter, recent training window helps.

## 69.3 Core ideas: Validate as you deploy, walk forward, hold out groups and know the limits

*Validate the way you deploy.* In production the model is trained on the past and used on the future. A validation that does the same (train before a date, test after it) measures that; a random split measures something easier.

**Walk-forward validation.** Repeating the train-then-test step at several dates: train on everything before each date, test on the following week. The series shows how stable the model is and when it starts to fail.

Figure 69.1 repeats the step six times, with days running across. In each row the first bar covers the training days and the second the test days. To the right stand the number of frauds in the test days and a bar for the PR-AUC (no unit, 0 to 1).

![Six rows on a scale of days 0 to 60. In each, a bar for the training days starts at day 0 and ends where the test days begin; each row trains on more days than the one above. Tested on days 21 to 27, PR-AUC is 0.296 on 54 frauds. Tested on days 28 to 34, PR-AUC is 0.632 on 61 frauds. Tested on days 35 to 41, PR-AUC is 0.461 on 42 frauds. Tested on days 42 to 48, PR-AUC is 0.495 on 70 frauds. Tested on days 49 to 55, PR-AUC is 0.281 on 75 frauds. Tested on days 56 to 59, PR-AUC is 0.186 on 20 frauds. A dashed line marks day 45, when the takeover gangs change their habits.](../images/ch69-figure-69-1.svg)

**Figure 69.1.** Test the way you will deploy: forward in time, again and again. The two weakest bars from day 49 on, hatched, come after the gangs changed; the last test period has only four days. Source: lab ch69_fraud_validation, `python -m labs.ch69_fraud_validation.validation_lab`, default seed.

**Group split.** A split that keeps every transaction of a customer or mule account on one side. If the same account appears in training and test, the model can score well by remembering it; holding out whole customers tests generalisation to new ones.

*Limits.* A test week has a few dozen frauds; its score moves by tenths with luck. And when tactics change, every estimate made from the past is optimistic; only monitoring ([Chapter 75](ch:75)) sees the change.

*Takeaway.* Test the way you will deploy, forward in time and repeatedly, report the spread and hold out whole customers, then let monitoring catch what no split can.

## 69.4 Worked example: Three splits said 0.49 to 0.56 and the actual result was 0.312

Each way of estimating assumes something different, and Table 69.1 sets that beside what each said for days 45 to 59.

**Table 69.1.** Three estimates against the actual result

| Split of days 0 to 44 | Assumes | Estimate | Actual on days 45 to 59 |
| --- | --- | --- | --- |
| Random 70/30 | the future is a random sample of the past | 0.541 | 0.312 |
| By customer | new customers behave like old ones | 0.491 | 0.312 |
| By time (train 0 to 29, test 30 to 44) | next month is like this month | 0.561 | 0.312 |

All three were optimistic by about 0.2, because the fraud changed.

*Steps to check the table.*

1. Take the three estimates from Table 69.1: 0.541, 0.491 and 0.561.
2. Subtract the actual 0.312 from each: 0.229, 0.179 and 0.249.
3. All three gaps are between 0.18 and 0.25, so about 0.2, and the by-customer estimate is the least optimistic.

*Try it with.* Compute the gap for the by-time estimate if the actual had been 0.45. Would you still call it optimistic by about 0.2?

## 69.5 Trade-offs in practice: Window size, training history, gaps and precision

- *More windows or bigger windows.* More windows show stability; bigger ones hold more frauds and less noise. Choose bigger windows when the series jumps from week to week; choose more windows when you need to see when the model starts to fail.
- *Expanding or sliding training.* All history gives more examples; recent history follows change, if its labels have matured. Choose a sliding window when tactics change often; choose all history when fraud is stable and examples are scarce.
- *Gap or no gap.* Leaving out immature days ([Chapter 68](ch:68)) avoids wrong labels and makes the test week further from training.
- *Precision of the estimate.* Report a range, not a point ([Chapter 73](ch:73)).

## 69.6 Common mistakes: Four ways to trust a validation too much

- *Random splits for time-ordered data.* They mix the future into training.
- *One test window.* Its score is one draw.
- *Tuning on the test set.* Choose thresholds and settings on a validation window, then test once.
- *Treating the estimate as a promise.* Monitor after launch.

## 69.7 The lab: Three estimates and a walk forward

*Goal.* Estimate how a model trained on days 0 to 44 will do on days 45 to 59 with three splits and compare with the truth; then walk forward week by week.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch69_fraud_validation/validation_lab.py`. The takeover gangs change their habits from day 45 ([Chapter 66](ch:66)). Each fit is the logistic regression from `labs/fraud/model.py`.

The three estimates and the truth:

```python
def estimates(seed=69):
    """Returns (random split, customer split, time split, truth) PR-AUC."""
    txns, _, rows = data.load()
    y = [int(x.fraud) for x in txns]
    known = [i for i, x in enumerate(txns) if x.day < 45]
    future = [i for i, x in enumerate(txns) if x.day >= 45]
    rng = random.Random(seed)
    shuffled = list(known)
    rng.shuffle(shuffled)
    cut = int(len(shuffled) * 0.7)
    random_est = fit_score(sorted(shuffled[:cut]), sorted(shuffled[cut:]), rows, y)
    senders = sorted({txns[i].sender for i in known})
    held = set(rng.sample(senders, k=len(senders) * 3 // 10))
    by_customer = fit_score([i for i in known if txns[i].sender not in held],
                            [i for i in known if txns[i].sender in held], rows, y)
    by_time = fit_score([i for i in known if txns[i].day < 30],
                        [i for i in known if txns[i].day >= 30], rows, y)
    truth = fit_score(known, future, rows, y)
    return random_est, by_customer, by_time, truth
```

*Steps.*

1. Run `python -m labs.ch69_fraud_validation.validation_lab`.
2. Compare the three estimates with the truth; read the walk-forward series.
3. Start later with longer windows: `--first-day 30 --window-days 10`.

*Results to expect.* Table 69.2 gives the results (from the lab, default seed).

**Table 69.2.** Lab results: three estimates and a walk forward

| Run | Result |
| --- | --- |
| Part A, random split | PR-AUC 0.541 |
| Part A, split by customer | 0.491 |
| Part A, split by time | 0.561 |
| Part A, actual on days 45 to 59 | 0.312 |
| Part B, test weeks from days 21 / 28 / 35 / 42 / 49 / 56 | 0.296 / 0.632 / 0.461 / 0.495 / 0.281 / 0.186 |
| `--first-day 30 --window-days 10` | days 30 to 39: 0.541; 40 to 49: 0.505; 50 to 59: 0.232 |

Every estimate from the past was about 0.2 too high; the walk forward shows both the noise from week to week and the fall after day 45.

*When your result differs.* The data and splits use fixed seeds, so Table 69.2 must match exactly. If it differs, check that `estimates` still uses `seed=69` and that you left `--first-day` and `--window-days` at their defaults for the first rows.

*Limits of the lab.* Each test week holds only a few dozen generated frauds, and one change of tactics on day 45 is built in. Training uses the labels as finally known, with no maturity gap, which flatters every score a little. Real fraud changes in more ways, at unknown dates, and the lab has no real customers.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say what each split assumes.
- [ ] I can say why the first test week scores low.
- [ ] I can say which of these numbers I would report, and how.

## 69.8 Exercises and review questions: Recall the splits, measure the gap, extend the lab

The answers are under Chapter 69 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Why should validation follow time for a fraud model?
2. What does walk-forward validation show that one split does not?
3. Why are all the estimates too high here?

*Apply*

4. A random split estimates a PR-AUC of 0.541 and the model scores 0.312 on the next fortnight. By how much was the estimate out, and as a share of the estimate?

*Extend the lab*

5. Repeat the random split with five different shuffles. How much does the estimate move?
6. Walk forward with 14-day windows from day 17.
7. For days 49 to 55, train on all earlier days, the last 21 days and the last 14 days. Does recency help?

*Diagnose*

8. A team reports the PR-AUC of its best test week, 0.632, as the score to expect next month. Find the error.

*Interview question*

9. "How would you validate a fraud model before launch, and what would you promise the business about its performance?"

*Write your own*

10. Take six weeks of one number you can count, such as loaves sold at the canteen. Forecast each of the last four weeks as the mean of all the weeks before it. Tabulate the four errors, give their mean and the worst, and say what you would promise the manager.

## 69.9 Design record: A decision record for the validation plan

The forward split forecast 0.561 and the model then scored 0.312, so Table 69.3 records a way of testing and promises no score. In your version (template in Appendix A), list the dates on which your own data changed.

**Table 69.3.** Decision record for the validation plan

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Split | Forward in time, with a maturity gap | The random, customer and time splits said 0.541, 0.491 and 0.561 against an actual 0.312 on days 45 to 59 (from the lab) | The data is not time-ordered |
| Repeats | Walk forward at several dates | Weekly PR-AUC ran 0.296, 0.632, 0.461, 0.495, 0.281 and 0.186 on 42 to 75 frauds in each full week and 20 in the last four days (from the lab) | Weekly fraud counts change a great deal |
| Spread | Report a range, not a point | Five random shuffles gave 0.513, 0.624, 0.537, 0.499 and 0.563 (from the answer-key extensions) | More frauds are labelled |
| Training window | All earlier days | For days 49 to 55 all earlier days gave 0.281, the last 21 days 0.287 and the last 14 days 0.288 (from the answer-key extensions) | Fresher labels or new features arrive |
| After launch | Compare live results with the walk-forward series | Every estimate from the past was about 0.2 too high after day 45 (from the lab); monitoring is [Chapter 75](ch:75) | The tactics of the gangs change |

## 69.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Validation should run as a script that anyone can repeat, with the cut-off dates, the gap and the seed written beside the result. Release approval usually needs one number, so agree early with risk staff which one it is and how wide its range is. Hold out customers as well as time if the model could memorise individuals, and keep one final test window untouched until the end. A validation score is a forecast made under old conditions: say so in the release note.

*Review checklist.*

- Does the split follow time, with a gap for immature labels?
- Is the result a series over several dates, not one window?
- Is a range reported, with the number of frauds in each window?
- Were thresholds and settings chosen on a validation window, not the test window?
- Could the same customer or account appear on both sides?
- Does the release note say what the estimate cannot see?

*Failure stories.* In the lab, every estimate made from days 0 to 44 said 0.49 to 0.56 and the model scored 0.312 once the takeover gangs changed their habits (from the lab, default seed).

*Last checked.* December 2026. Section 5.10 of the cited book was checked: it covers time series cross-validation.

*Further reading.* Rob J. Hyndman and George Athanasopoulos, *Forecasting: Principles and Practice*, 3rd edition, OTexts, 2021, section 5.10 (time series cross-validation). [Chapter 68](ch:68) sets the maturity gap and [Chapter 73](ch:73) puts intervals on a score.

## 69.11 Summary: Validate forward in time, report the spread and let monitoring see what no split can

- Validate forward in time, at several dates, with a maturity gap.
- Report the spread, not one number; hold out customers if memorising is possible.
- No validation sees a change in tactics; monitoring must.

Further reading: Rob J. Hyndman and George Athanasopoulos, *Forecasting: Principles and Practice*, 3rd edition, OTexts, 2021, section 5.10 (time series cross-validation).
