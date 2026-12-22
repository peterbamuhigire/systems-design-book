# Chapter 72 answer key: Features and training-serving skew

## Lab steps

- **Step 2.** The serving code with no skew reproduces every batch feature exactly. With all four mistakes on days 30 to 44: amount against usual differs on 99.7% of transactions (mean instead of median), the sender's 24-hour count on 44.2% (since midnight), night on 8.9% (UTC), and the recipient's account age on 1.5% (stale copy).
- **Step 3.** At the launch threshold 0.030: no skew costs 234,800 (97 caught, 280 honest flagged, PR-AUC 0.561); since-midnight counts 280,300; the mean 398,900; UTC hours 219,400 (slightly cheaper, by chance of where the threshold falls); the stale copy 985,300 (88 caught, PR-AUC 0.527); all four together 1,141,000 (84 caught). PR-AUC barely moves for the first three: skew mostly shifts scores relative to a fixed threshold, and the stale copy, which touches the fewest transactions, costs the most.
- **Step 4.** Checking every 50th served transaction from days 30 to 37 (574) against a batch recomputation raises alerts for all four features at a 1% tolerance: 100.0%, 45.1%, 1.6% and 8.9%. The model trained with the registry's versions deploys; after sender_24h is redefined as version 2 the same model is refused.
- **Step 5.** With `--skews stale --tolerance 0.02`, only the account age differs (1.5% of test transactions; 1.6% of the sample), so the check passes it: the most expensive mistake slips under a 2% tolerance.

## Recall

1. Training-serving skew is any difference between the feature values a model was trained on and those it receives in production, from different code, data, time windows, defaults or time zones.
2. One definition per feature, computed by the same code for training and serving (or serving logs its features and training uses the logs), recorded in a registry with a version, owner and window.
3. Because skew shifts scores against a threshold chosen on clean features, and because it may touch only the transactions that matter; check the values, not only a ranking metric.

## Apply

4. The stale copy costs 985,300 − 234,800 = 750,500 more, and 985,300 ÷ 234,800 = 4.2, so about four times as much.

## Extend the lab

5. Measured with `python -m solutions.ch72_fraud_features.extensions`: with correct ages the model catches 32 of 32 takeovers and 65 of 71 scams; with the stale copy, 31 and 57. The stale copy changes 838 transactions, and 11 of the 103 frauds are among them: the newest accounts are where mule activity concentrates.
6. Measured, stale skew with tolerance 0: checking every 50th transaction (574) finds 1.6% mismatched; every 200th (144) finds 0.7%; every 1,000th (29) finds nothing. For a deterministic feature any mismatch is a bug, so the tolerance should be zero, and the sample must be large enough to contain the rare cases.
7. Measured: training and serving both on the mean gives PR-AUC 0.562 and a best cost of 240,300 at threshold 0.027 (97 caught, 291 honest flagged), close to the median's 234,800. The mean was not a bad feature; using a different one in serving was the bug.

## Diagnose

8. PR-AUC measures ranking and can stay the same while a stale feature copy moves scores across the threshold: the stale copy costs 985,300 against 234,800 with no skew (Table 72.1). Compare the served feature values with the replayed ones, and the cost at the operating threshold, not only PR-AUC.

## Interview question

9. Put each feature's definition in one place (a feature registry or store) with a name, version, owner and window; compute it with the same code for training (by replaying history point in time) and serving, or log the served values and train on the logs. Pin the model to the feature versions it was trained on and refuse to serve it otherwise. In production, log a sample of served features, recompute them offline and alert on any mismatch in deterministic features; watch distributions for the rest; and test serving code against batch code on recorded traffic before every release.

## Write your own

10. A good answer contains: (a) the two definitions side by side; (b) the share of cases that differ and the effect on one decision; (c) one definition with its unit, start, end, owner and version.

    Sample: reception times a wait from arrival, and the monthly report from registration. For 4 of 10 patients registration came 5 minutes after arrival, so 40% of the values differ, but the mean moves by only 2 minutes. The clinic calls in help when a wait passes 30 minutes. Two patients waited 32 minutes by the first definition and 27 by the second, so the report shows no need for help. Version 1: minutes from arrival to the start of the consultation, owned by the head of reception.

    The common mistake is to compare the two means, find them close and miss the cases on either side of the limit.
