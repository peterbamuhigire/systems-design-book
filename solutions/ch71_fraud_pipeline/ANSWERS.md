# Chapter 71 answer key: The training pipeline

## Lab steps

- **Step 2.** Two runs with seed 0 on the same data give the same data hash, the same model hash and PR-AUC 0.5579 on validation days 30 to 37. Seeds 1 to 5 give five different models with PR-AUC 0.4960, 0.5297, 0.5150, 0.5337 and 0.4987. The same seed with the training rows sorted by sender instead of by time gives a different data hash, a different model and PR-AUC 0.5638: row order is part of the data.
- **Step 3.** With labels known by day 52 (54 validation frauds) and a margin of 0.01: run 9 (log loss, 3 epochs, seed 0, PR-AUC 0.5579, expects 52.6 frauds) becomes version 1. Run 10 (weighted loss) is rejected because it expects 245.6 frauds. Run 11 (6 epochs) has the better PR-AUC, 0.5637, but is rejected because it expects only 33.6. Run 12, the first model with seed 10, reaches 0.5702 and is promoted as version 2, although nothing changed but the seed.
- **Step 4.** Retraining version 2 from its recorded config gives the same data, code and model hashes. Rolling back makes version 1 current; the history reads 1, 2, 1. Thirteen runs are in the log.
- **Step 5.** With `--margin 0.03 --label-day 38`, only 20 validation frauds are labelled by day 38, so every run expects 1.5 to 12 times as many frauds as are labelled and all four are rejected; the registry stays empty.

## Recall

1. The config, the exact training data (including its order), the training code, and the random seed; record a hash of each with the model's hash and results.
2. The log is append-only so that no run's result can be quietly changed or deleted, and the registry keeps history so that anyone can say which data, code and settings produced the model in production, rebuild it, compare it with a challenger, and roll back to the previous one.
3. A single run's score includes luck from the seed: here seeds alone move PR-AUC by more than the promotion margin.

## Apply

4. The spread is 0.5579 − 0.4960 = 0.0619, about 0.06. Divided by the margin: 0.0619 ÷ 0.01 = 6.19, so about six times the margin.

## Extend the lab

5. Measured with `python -m solutions.ch71_fraud_pipeline.extensions`: seeds 0 to 19 give PR-AUC from 0.4960 to 0.5712 (median 0.5520); 2 of the 19 other seeds beat seed 0 by the 0.01 margin, so a registry that compares single runs promotes seed luck about one time in ten.
6. Measured: on the mean of seeds 0 to 4, 3 epochs reach PR-AUC 0.5265 (standard deviation 0.0230) and expect 50.5 of 54 frauds; 6 epochs reach 0.5685 (0.0116) and expect 43.0. Six epochs is better and steadier, and its calibration passes on the mean; the single-run registry rejected it because seed 0 happened to expect 33.6.
7. Measured: labels known by day 52 and day 44 give different config hashes but the same data hash and the same model, because every training-day fraud is reported by day 44 (only the validation labels differ: 54 against 41). Labels known by day 40 change the data hash and the model. The data hash shows whether a config change really changed what the model learned from.

## Diagnose

8. One run includes luck from the seed: seeds 0 to 3 give PR-AUC 0.5579, 0.4960, 0.5297 and 0.5150, a spread of 0.0619, about six times the 0.01 margin. Compare means over several seeds, and promote only when the gain exceeds the spread and the calibration check passes.

## Interview question

9. Make every run a function of recorded inputs: versioned data snapshot (hash, including order), config, code commit, environment and seed; log each run append-only with its outputs and metrics. Promote through a registry with automatic checks (validation on matured labels, calibration, slices, a margin judged over several seeds or with a confidence interval) and a human sign-off for production; keep the previous version deployable so rollback is one step; and rebuild the champion from its record now and then to prove the record is complete.

## Write your own

10. A good answer contains: (a) the data with its date and order, the version of the method and any setting; (b) a rule with a measured margin, checked on more than one month; (c) the old version kept, with one step to return to it.

    Sample: the stock report needs the stock sheet exported on 30 November (412 rows, sorted by item code), price list 7 and formula sheet 3. A colleague rebuilds 8,460,000 shillings exactly. A hand count gives 8,400,000, so version 3 is out by 60,000, or 0.71%. Version 4 gives 8,395,000, out by 5,000, or 0.06%. The rule: replace the old version if the error falls by at least 0.5 points in each of three months. November passes with 0.65 points; wait for two more, and keep version 3 ready.

    The common mistake is to replace the old version after one good month, which may be luck.
