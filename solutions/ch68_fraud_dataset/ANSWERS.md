# Chapter 68 answer key: Dataset and ETL

## Lab steps

- **Step 2.** Adding "a complaint on this account within 7 days", computed as of each transaction, leaves PR-AUC at 0.559 (the feature barely helps, because complaints come after fraud). Computed from the extract, which already holds the complaints filed after each transaction, it makes the offline report say 0.638; scored on the feature production can actually compute, that model reaches only 0.431, worse than not having the feature. Training on days 0 to 29 with labels as they will eventually be known gives PR-AUC 0.561 on days 30 to 44. With labels as known on day 30, 48 of the 243 training frauds are still labelled honest and PR-AUC falls to 0.535; leaving out the last 14 days (labels not yet mature) removes those 48 and gives 0.536 from half the rows.
- **Step 3.** With `--snapshot-day 40 --maturity-days 7`: 39 of 306 frauds are unreported on day 40 (PR-AUC 0.570 against 0.590 with eventual labels); leaving out 7 days still leaves 11 unreported, and PR-AUC 0.619 on the short test window (days 40 to 44), where differences of a few hundredths are noise.

## Recall

1. Every feature must be computed only from what was known at the moment of the transaction: no data from later in the day, no fields updated after the fact (a complaint, a block, an account status).
2. The fraud itself changed the field (a complaint, a frozen account, a refund), so it carries the answer. It looks excellent offline and is still empty when the decision is made; a model that leans on it can do worse than one that never saw it.
3. Label delay is the time between a fraud and its report. Fraud not yet reported on the day the data is taken is labelled honest, so recent days hold wrong labels. Leave out the most recent days, for about as long as the typical report delay.

## Apply

4. Labelled honest: 243 − 195 = 48. Share: 48 ÷ 243 = 0.198, or about 20% (a fifth) of the training frauds.

## Extend the lab

5. Measured with `python -m solutions.ch68_fraud_dataset.extensions`: leaving out the last 7, 14 and 21 days trains on 80,640, 55,791 and 31,244 rows with 173, 127 and 72 frauds, and PR-AUC 0.475, 0.536 and 0.489: too short a gap keeps unreported fraud, too long throws away data. Choose the window by the report delay: about 14 days here, where PR-AUC peaks at 0.536 and enough frauds remain; confirm it with the measured delays of Chapter 66. With so few test frauds, part of these differences is noise (Chapter 73).
6. Measured: training on day 45, 40 of 346 frauds are unreported (306 labelled); leaving out 14 days keeps 251 labelled frauds and none unreported.
7. Measured: computing "amount compared with usual" against the customer's median over the whole extract gives offline PR-AUC 0.527 and 0.521 on production's features: a mild leak, but the offline number is still wrong in the flattering direction.

## Diagnose

8. The median over the whole extract includes the customer's later transactions, so the feature looks forward in time. Offline PR-AUC is 0.527 against 0.521 on production's features (exercise 7): a mild leak, but still flattering. Compute the median from transactions before each one (point-in-time).

## Interview question

9. Build training data from an append-only event log: for each transaction, compute features with an as-of join against the feature history (Chapter 72), never against current tables; attach labels from fraud reports with their report time, and train only on transactions old enough for their labels to be mature (or model the delay). Version each dataset snapshot with its extraction time and code version (Chapter 71), and test for leakage by checking that no feature uses data timestamped after its transaction.

## Write your own

10. A good answer contains: (a) the day of the prediction, with a date for every column; (b) each leak named, with what writes it; (c) a maturity window taken from the usual delay before the outcome is recorded.

    Sample: the prediction is made on 1 March. Days absent in February, the mid-term mark of 20 February and the fee balance on 1 March are known by then, so keep them. "Report card not collected" is written after the pupil has gone and "days absent this year" counts later days, so both leak. For last year's training rows, 9 of the 40 pupils who left were still listed as present on the snapshot day: 9 / 40 = 22.5% wrong labels. The school usually records a leaver three weeks into the new term, so leave out rows younger than 21 days.

    The common mistake is to take the columns as they stand in today's register and not as they stood on the day of the prediction.
