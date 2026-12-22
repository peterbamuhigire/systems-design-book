# Chapter 73 answer key: Measuring with uncertainty

## Lab steps

- **Step 2.** On days 30 to 44 (103 frauds), with 200 bootstrap resamples: the 3-epoch model's PR-AUC is 0.561 with a 95% interval of 0.468 to 0.644; the 6-epoch model's is 0.569, interval 0.473 to 0.646. Paired on the same resamples, 6 minus 3 epochs is +0.007 with an interval of -0.047 to +0.053, and 6 epochs is ahead in 65% of resamples: this test set cannot tell the two apart.
- **Step 3.** To detect a catch rate of 90% against 85% at 5% significance with 80% power needs 683 frauds per arm; at 6.9 frauds a day split in two, about 199 days. Simulated power is 13% after 14 days (48 frauds per arm), 20% after 30 days (103) and 47% after 90 days (309).
- **Step 4.** In 200 A/A tests (the same model in both arms, customers split by a salted hash), testing once after 30 days finds 8.0% "significant", a little above the 5% expected; testing every day and stopping at the first p below 0.05 finds 31.5%.
- **Step 5.** At the threshold 0.030, on days 30 to 44: busy customers have 233 of 46,794 honest transactions flagged, 0.50% (interval 0.43% to 0.57%), and 82 of 87 frauds caught; quiet ones 32 of 5,007, 0.64% (0.42% to 0.90%), and 15 of 16; new ones 20 of 2,294, 0.87% (0.50% to 1.30%), with no frauds. Quiet minus busy runs from -0.08 to +0.41 percentage points, which includes zero.
- **Step 6.** With `--lift 0.1 --salts 50 --resamples 100`: detecting 95% against 85% needs 138 frauds per arm, about 41 days, and simulated power is 40%, 68% and 99% at 14, 30 and 90 days. With 50 A/A tests, 6.0% are significant at the end and 38.0% with daily peeking. With 100 resamples the intervals move slightly (for example 0.468 to 0.643 for 3 epochs): fewer resamples, rougher intervals.

## Recall

1. Resample the test transactions with replacement many times, recompute the metric on each resample, and take the middle 95% of the values.
2. Because both models are scored on the same transactions, their errors are correlated; the paired difference cancels the shared luck of the test set and gives a narrower, fairer interval than two separate intervals.
3. Power is the chance that a test detects an effect of a given size if it is real. Fraud is rare, so the number of frauds, not of transactions, limits power.

## Apply

4. The interval is 0.644 − 0.468 = 0.176 wide. The difference of 0.007 is 0.007 ÷ 0.176 = 0.04 of that width, about one twenty-fifth.

## Extend the lab

5. Measured with `python -m solutions.ch73_fraud_measurement.extensions`: seed 10 minus seed 0 on days 30 to 37 is +0.0123 with a 95% interval of -0.0254 to +0.0502. The interval includes zero: Chapter 71's promotion of seed 10 had no support.
6. Measured: analysing the A/A tests per customer (each customer's flag rate, compared between arms) gives 3.5% significant, at or below the 5% expected, so the set-up does not invent winners. Arms were assigned by customer, so the customer, not the transaction, is the independent unit; counting transactions as independent overstates certainty (8.0%).
7. Measured: looking every day but requiring p below 0.05/30 gives 1.5% false positives, against 31.5% with p below 0.05 at every look. Correcting for repeated looks restores the error rate, at the price of needing a larger effect to stop early; a planned sequential test is the usual answer.

## Diagnose

8. Two extra frauds out of about 40 is well inside the noise: power depends on the number of frauds, not transactions, so an interval on the difference between the two arms will span zero. Report that interval and the power, and run the test long enough to see the smallest effect worth acting on.

## Interview question

9. Fix the decision, the metric (frauds caught, loss, customers wrongly blocked) and the smallest effect worth acting on before starting; compute the number of frauds needed and therefore the duration; randomise by customer and analyse by customer; run an A/A test to check the set-up; do not stop early unless the plan allows it (sequential boundaries); report the difference with a confidence interval and the guardrail metrics. When fraud is too rare for an online test, compare models offline on a long shadow period with paired bootstrap intervals, and use the online test mainly for guardrails such as false alarms and latency.

## Check two groups

10. Measured with `--quiet 15`: 18 of 2,383 honest transactions are flagged for quiet customers (0.76%) and 247 of 49,418 for the others (0.50%). The gap grows from 0.14 to 0.26 percentage points, but its interval widens too, to -0.09 to +0.65, because only 363 customers are now quiet instead of 660. Zero is still inside. Tell the manager that these days neither prove the model unfair nor prove it fair. Collect more days, read the 18 false alarms and fix the definition of the group before looking again.

    The common mistake is to try several cut-offs and report the one with the widest gap: that is peeking, with groups in place of days.

## Write your own

11. A good answer contains: (a) draws with replacement, ten to a round; (b) the twenty means in order, with the interval left after dropping one at each end, the middle 90%; (c) a decision that uses the interval and not only the mean.

    Sample: the waits are 4, 6, 7, 9, 10, 12, 13, 15, 20 and 24 minutes, with a mean of 12.0. Twenty rounds gave means from 8.8 to 15.7. Without those two, the interval is 9.0 to 15.6 minutes. Another route is said to take 10.5 minutes on average. That is inside the interval, so ten waits cannot show that it is better: time more days on both routes first.

    The common mistake is to draw without putting the slip back, which gives the same mean every time.
