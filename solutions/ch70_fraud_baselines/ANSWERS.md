# Chapter 70 answer key: Baselines, calibration and error analysis

## Lab steps

- **Step 2.** On test days 30 to 44 (103 frauds), each scorer at its own cheapest threshold (friction 500): the analyst's rules reach PR-AUC 0.055, catch 86 frauds and flag 1,229 honest transactions, costing 1,509,800; scoring by amount against the sender's usual amount alone reaches PR-AUC 0.020 and costs 2,970,700 (69 caught, 3,890 honest flagged); logistic regression reaches PR-AUC 0.561 and costs 234,800 (97 caught, 280 honest flagged). The model earns its complexity: it costs about a sixth of the rules.
- **Step 3.** Platt scaling is fitted on days 30 to 37 and judged on days 38 to 44, where 49 frauds happened. The plain model's scores add up to 43.1 expected frauds (Brier 0.00127); the weighted-loss model's add up to 180.1 (Brier 0.00445), nearly four times the real number; after Platt scaling they add up to 46.7 (Brier 0.00145). PR-AUC is 0.564 for the plain model and 0.523 for the weighted model before and after scaling: calibration changes what the scores mean, not their order.
- **Step 4.** At threshold 0.030 the model catches all 32 takeovers and 65 of 71 scams; 87 of 93 person-to-person frauds and all 10 cash-outs. Of the 280 honest transactions it flags, 245 are transfers to a new recipient.
- **Step 5.** With `--friction 2000 --split-day 35`: the rules cost 3,353,300 and the model 654,800; on days 35 to 44 (64 frauds) the plain model expects 57.9, the weighted model 262.9 and the weighted model after Platt scaling 64.4.

## Recall

1. A baseline says what the model must beat to be worth running. Without the rules' cost, "PR-AUC 0.561" has no reference point.
2. A score is calibrated when, among transactions scored about p, a fraction p are fraud. Check it with a reliability table (score bands against observed rates), the sum of scores against the count of frauds, and the Brier score.
3. Platt scaling applies an increasing function to the score, so the order of transactions, and therefore PR-AUC and ROC-AUC, cannot change.

## Apply

4. The weighted model is too high by 180.1 − 49 = 131.1 frauds. As a multiple of the real count: 180.1 ÷ 49 = 3.68, about 3.7 times.

## Extend the lab

5. Measured with `python -m solutions.ch70_fraud_baselines.extensions`, on days 38 to 44: the weighted model's 212 transactions scored 0.20 or more average 0.813 but only 22.2% are fraud; its 48 transactions scored 0.05 to 0.20 average 0.117 against 4.2% fraud. After Platt scaling, the 40 transactions scored 0.20 or more average 0.669 against 52.5% fraud, and the 284 scored 0.01 to 0.05 average 0.018 against 8.8%. Scaling fixes most of the overconfidence; with 49 frauds the bands are small and noisy.
6. Measured: 102 test transactions happen within a day of a SIM swap and 34 of them are fraud. Adding "always flag after a SIM swap" on top of the model catches the same 97 frauds and flags 314 honest transactions instead of 280, so the cost rises from 234,800 to 251,800. The model has already learned the swap signal; the rule only adds friction for honest customers who changed their SIM.
7. Measured: the model misses 6 frauds at threshold 0.030, all scams sent person to person to a new recipient, all under 30,000 and 2.2 to 3.8 times the sender's usual amount; five of the six recipient accounts are 30 to 53 days old. They look like the honest transfers the model also flags. Features that might separate them: how many senders a recipient has received from in the past week, or whether the sender just received a call or SMS from an unknown number (if the operator may use it).

## Diagnose

8. Weighting fraud by 50 pushes every score up, so the scores are good for ranking but not probabilities: 180.1 expected frauds is 131.1 too high, 3.7 times the 49 that happened. Recalibrate on matured labels (Platt scaling) before anyone reads a score as a probability or sets a threshold from it.

## Interview question

9. Show a baseline first: the current rules' cost, catch and friction on the same held-out period, and the model's. Then check calibration (reliability table, expected against actual frauds) because thresholds and investigator queues depend on what scores mean; recalibrate with Platt or isotonic scaling on later data if needed. Break results down by fraud kind, channel and customer group, list the misses, and agree that the model must not be much worse for any important slice. Keep a cheap rule for patterns the model cannot see yet, but only where it is shown to pay.

## Write your own

10. A good answer contains: (a) ten chances written before the events; (b) the expected count against the real one; (c) both Brier scores and a verdict that compares them.

    Sample: for ten deliveries the chances of lateness were 0.1 four times, 0.3 three times and 0.6 three times, a sum of 3.1. Three were late: none of the first group, one of the second and two of the third. The Brier score is (4 × 0.01 + 2 × 0.09 + 0.49 + 2 × 0.16 + 0.36) / 10 = 0.139. Last month's rate was 0.3; giving 0.3 every time scores (3 × 0.49 + 7 × 0.09) / 10 = 0.21. The forecaster beats the baseline, but ten events are few.

    The common mistake is to stop at the sum: 3.1 against 3 looks perfect, and always saying 0.3 would have matched it too.
