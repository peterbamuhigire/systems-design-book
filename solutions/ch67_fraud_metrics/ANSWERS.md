# Chapter 67 answer key: Metrics and loss functions

## Lab steps

- **Step 2.** On test days 30 to 44 (54,246 transactions, 103 frauds), allowing everything is 99.81% accurate and the model at a 0.5 threshold 99.85%: accuracy cannot tell them apart. The model's ROC-AUC is 0.9981, which sounds nearly perfect, while its PR-AUC is 0.561 against 0.0019 for a random score: at its cheapest threshold, 280 of the 377 transactions it flags (about three quarters) are honest. Plain log loss gives PR-AUC 0.561 and a best expected cost of 234,800 (threshold 0.030: 97 frauds caught, 280 honest flagged); class-weighted loss (each fraud counts 50 times) gives 0.506 and 233,000 (threshold 0.099); focal loss 0.536 and 261,300 (threshold 0.147). The weighted and focal models rank about as well; they mainly move the scores, so their best thresholds differ. With the plain model, a 0.5 threshold costs 4,997,800 (32 frauds caught), more than twenty times the cost at 0.03.
- **Step 3.** With `--friction 2000 --pos-weight 10`: the plain model's best cost is 654,800 at the same threshold, the weighted model (weight 10) reaches PR-AUC 0.592 and costs 672,900 at threshold 0.237, and focal loss costs 760,800.

## Recall

1. With 0.19% fraud, a model that never flags anything is 99.8% accurate; accuracy measures the honest majority.
2. ROC-AUC compares frauds with all honest transactions, most of them easy; PR-AUC measures precision among the transactions the model actually flags, which is what investigators and customers feel.
3. Pick the threshold that minimises expected cost: missed fraud amount plus a friction cost for each honest transaction flagged, measured on held-out data.

## Apply

4. Honest transactions flagged: 400 − 90 = 310. Friction: 310 × 500 = 155,000. Total cost: 600,000 + 155,000 = 755,000.

## Extend the lab

5. Measured with `python -m solutions.ch67_fraud_metrics.extensions`: weighting each fraud 1, 10, 50 and 200 times gives PR-AUC 0.561, 0.592, 0.506 and 0.325 and best cost 234,800, 286,300, 233,000 and 341,800. Moderate weighting can help ranking a little; heavy weighting hurts it, and with 103 test frauds, small differences are noise (Chapter 73).
6. Measured: focal loss with gamma 0, 1, 2 and 5 gives PR-AUC 0.487, 0.520, 0.536 and 0.525. Down-weighting easy examples helps up to a point.
7. Measured: with friction 100, 500 and 2,000 per honest transaction flagged, the best threshold is 0.014, 0.030 and 0.030, catching 102, 97 and 97 frauds and flagging 514, 280 and 280 honest transactions, at costs of 60,400, 234,800 and 654,800. Cheap friction justifies flagging more.

## Diagnose

8. ROC-AUC measures ranking against thousands of easy honest transactions; it says nothing about the cut-off. At 0.5 the model catches only 32 of the 103 frauds (Table 67.1) and costs 4,997,800; at 0.03 it catches 97 and costs 237,800. Choose the threshold by expected cost, not by a default.

## Interview question

9. Use precision and recall at the operating threshold, PR-AUC to compare models' ranking, and expected cost (fraud lost plus friction by action) to choose thresholds, reported per fraud type and with confidence intervals. Train with log loss, perhaps mildly weighted or focal; calibrate scores (Chapter 70) so thresholds mean probabilities; and re-tune thresholds when costs or fraud rates change rather than retraining.

## Write your own

10. A good answer contains: (a) the two prices, for a miss and for a false alarm; (b) four counts for each cut-off, adding up to 1,000; (c) a choice made by total cost, not by accuracy.

    Sample: 10 of 1,000 packs are expired; a miss costs 20,000 shillings and a false alarm 500. The high cut-off flags 5 packs, 4 of them expired: accuracy 99.3%, precision 80%, recall 40%, cost 6 × 20,000 + 1 × 500 = 120,500. The low cut-off flags 39 packs, 9 of them expired: accuracy 96.9%, precision 23%, recall 90%, cost 1 × 20,000 + 30 × 500 = 35,000. Use the low cut-off, although its accuracy is worse.

    The common mistake is to report accuracy alone, which here favours the cut-off that misses six packs in ten.
