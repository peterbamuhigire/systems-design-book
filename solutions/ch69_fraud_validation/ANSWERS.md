# Chapter 69 answer key: Validation

## Lab steps

- **Step 2.** Estimating how a model trained on days 0 to 44 will do on days 45 to 59: a random 70/30 split of days 0 to 44 says PR-AUC 0.541, a split by customer 0.491, and a split by time (train 0 to 29, test 30 to 44) 0.561. On days 45 to 59 it actually scores 0.312: the takeover gangs changed their habits on day 45, and no split of past data can see that. Walking forward with 7-day windows, PR-AUC is 0.296, 0.632, 0.461, 0.495, 0.281 and 0.186 for test weeks starting on days 21, 28, 35, 42, 49 and 56 (with 54, 61, 42, 70, 75 and 20 frauds): week-to-week spread is large, and the last two weeks show the change.
- **Step 3.** With `--first-day 30 --window-days 10`: PR-AUC 0.541 for days 30 to 39, 0.505 for days 40 to 49 and 0.232 for days 50 to 59.

## Recall

1. Train only on the past and test on the future, the way the model will be used; a random split mixes future fraud patterns and the same customers' transactions into training.
2. Repeat the train-then-test step at several points in time and look at the series of results, not one number.
3. Each test window holds a few dozen frauds, so one window's PR-AUC moves by tenths with luck alone; and the world changes (Chapter 75).

## Apply

4. The estimate was out by 0.541 − 0.312 = 0.229, about 0.23. As a share of the estimate: 0.229 ÷ 0.541 = 0.423, or about 42%.

## Extend the lab

5. Measured with `python -m solutions.ch69_fraud_validation.extensions`: five different random shuffles give PR-AUC 0.513, 0.624, 0.537, 0.499 and 0.563. One random split is one draw from a wide range.
6. Measured: 14-day windows starting on days 17, 31 and 45 give 0.573, 0.514 and 0.321 (116, 95 and 143 frauds); the drop after day 45 is clear with bigger windows.
7. Measured: for days 49 to 55, training on all earlier days gives 0.281, on the last 21 days 0.287, on the last 14 days 0.288. Recency barely helps when the new pattern is not yet in the labels: the fix is fresher labels and new features (Chapter 75), not a shorter window.

## Diagnose

8. One window is one draw. In Figure 69.1 the weeks run from 0.632 down to 0.186, and a test week holds only a few dozen frauds. Tactics also changed on day 45, so every estimate from the past was about 0.2 too high. Report the series and its spread, and monitor after launch (Chapter 75).

## Interview question

9. Validate forward in time with a maturity gap (Chapter 68): train on data up to a cut-off, skip the days whose labels are immature, test on the following weeks, and repeat for several cut-offs; report the mean and spread, per fraud type, with confidence intervals (Chapter 73). Hold out customers as well if the model could memorise individuals. Use the same procedure to choose hyperparameters and thresholds, and after launch keep comparing live performance with the walk-forward estimates (Chapter 75).
