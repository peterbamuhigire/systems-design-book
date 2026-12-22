# Chapter 75 answer key: Monitoring and retraining

## Lab steps

- **Step 2.** Daily PSI against the training days: the score stays below 0.05 before day 45 (max 0.048) and below 0.07 after (max 0.068); swap_24h never exceeds 0.004. The only feature to drift is new_recipient (max 0.181 before day 45, 0.231 after), and it raises the only alarms, on days 50, 51, 56 and 59. It drifts because first payments fall from 24.8% of transactions on days 0 to 29 to 11.4% on days 30 to 44 and 9.3% on 45 to 59, as the record of who has paid whom fills up from day 0: a harmless change. The real change, the takeover gangs waiting longer after the SIM swap, moves no input distribution, because frauds are two in a thousand transactions.
- **Step 3.** Recall by 5-day window, as known 3 days after the window and final: days 30 to 34 95% (19/20) and 97%; 35 to 39 100% (12/12) and 88%; 40 to 44 100% (21/21) and 95%; 45 to 49 58% (15/26) and 75%; 50 to 54 62% (20/32) and 67%; 55 to 59 32% (10/31) and 38%. Takeovers caught fall from 14/14, 5/5 and 13/13 to 9/20, 13/25 and 7/25. Early figures use only frauds reported quickly, mostly takeovers, so they are noisy and can sit on either side of the final ones; but the fall after day 45 shows within days.
- **Step 4.** On days 45 to 59: keeping version 1 costs 1,492,300 (87 caught, 239 honest flagged, 29 of 70 takeovers); retraining every 5 days on everything so far costs 1,446,500 (92, 334, 33/70); retraining with the new feature swap_72h costs 1,216,700 (100, 327, 41/70).
- **Step 5.** With `--alarm 0.1 --lag 7 --every 15`: new_recipient alarms on 29 of 30 days from day 31, so the lower alarm level is all noise. Recall known after 7 days is closer to final (for example 27/39 = 69% against 75% for days 45 to 49). Retraining once, on day 45, costs 1,174,800 (106 caught, 479 honest flagged, 36 takeovers); with swap_72h it costs 1,779,500 and catches only 15 takeovers, because on day 45 no late-style takeovers have been reported yet, so the new feature has nothing to learn from.

## Recall

1. PSI compares the share of values in each bin now with the share at training time: the sum over bins of (now − then) × ln(now / then). Above 0.2 is commonly read as a large shift.
2. Because fraud is rare, a change in fraud behaviour barely moves the input distributions; and inputs can drift for harmless reasons. Drift is a reason to look, not a measure of harm.
3. Labels arrive days to weeks later, so recent performance is measured on the frauds reported quickly, which are not representative; report it with its maturity and update it as labels arrive.

## Apply

4. 52 − 26 = 26 frauds, half of them, were still unreported after 3 days. Recall rose from 15 ÷ 26 = 58% to 39 ÷ 52 = 75%, a rise of 17 percentage points.

## Extend the lab

5. Measured with `python -m solutions.ch75_fraud_monitoring.extensions`: version 1 raises 25.5 alerts a day on days 30 to 44 and 21.7 on days 45 to 59 (range 7 to 31). Alert volume is available at once and does fall, by 15%, but daily swings are far larger than that: on its own it would not raise an alarm.
6. Measured: retraining every 5 days only on days whose labels have matured (at least 14 days old) costs 1,835,800 (76 caught, 217 honest flagged), worse than keeping version 1: the training data never contains the new pattern. Fresh but incomplete labels beat complete but stale ones here.
7. Measured, takeovers caught per window: version 1 9/20, 13/25, 7/25; retraining with swap_72h 8/20, 15/25, 18/25. The new feature helps only once the new pattern has been reported and enters training; monitoring by fraud kind shows which feature to add.

## Diagnose

8. Input drift watches the features, and the change on day 45 was in how takeovers happen, not in the features' distributions. Monitor outputs and outcomes too, and report recall with its label maturity, since late labels make early recall look worse or better than the final figure.

## Interview question

9. Monitor at three levels: inputs (PSI per feature, missing values, skew checks from Chapter 72), outputs (alert volume, score distribution, calibration as labels arrive) and outcomes (recall and losses by fraud kind and by report date, with label maturity shown), plus fraud reported by customers that the model missed, which is the earliest outcome signal. Alarm on outcomes, investigate on drift. Retrain on a schedule using the freshest labels, check each retrain through the Chapter 71 registry and Chapter 74 shadow comparison, and when performance falls for one fraud kind, look for the feature that changed meaning, not only for more data.

## Write your own

10. A good answer contains: (a) three signals, with the delay before each is known; (b) an alarm limit tried on real or invented figures; (c) a named person and a first step, with unfinished weeks marked as such.

    Sample: a farm watches feed used each day (input), eggs collected each day (output) and bad eggs returned within two weeks of sale (outcome). It sells 600 eggs a week. Feed and eggs stay level for four weeks. Returns are 12, 12, 30 and, so far, 15: 2%, 2%, 5% and 2.5%. With a limit of 4% the alarm rings for week 3 only, and neither other signal moved. Week 4 is only half reported, so it is not good news yet. The storekeeper checks the store's temperature first.

    The common mistake is to read the newest week as an improvement when its reports have not all arrived.
