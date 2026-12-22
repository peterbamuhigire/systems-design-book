---
title: "Metrics and loss functions"
description: "A model that is 99.85% accurate may still be worth nothing. Choose metrics, a loss and a threshold that reflect the cost of fraud, then test it in a lab."
chapter: 67
part: 7
needs: [66]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 66](ch:66). You will meet: PR-AUC, focal loss, expected-cost threshold. Time: about 1.5 hours to read, 1 hour for the lab.*

![A woman in a headwrap leans over a wide wooden tray holding hundreds of pale beans. Her fingers have found the only two bad ones, which stand out in a different colour. Behind her a man stacks sacks in the store.](../images/ch67-opening.svg)

**Opening picture.** Two bad beans in a whole tray. Call every bean good and you are nearly always right, yet you have found nothing.

## 67.1 The problem: A model that is 99.85% accurate may still be worth nothing

The fraud team has a first model and a report that says it is 99.85% accurate with a ROC-AUC of 0.998. Both numbers are true, and neither says whether the model is worth deploying. Fraud is about two transactions in a thousand: almost any model is accurate, and almost any model ranks an average fraud above an average honest payment.

Which numbers would show that the model is worth deploying for the decision in [Chapter 66](ch:66), and where should its cut-off sit?

## 67.2 Learning goals: Choose metrics, a loss and a threshold that reflect the cost of fraud

By the end of this chapter you will be able to:

- explain why accuracy and ROC-AUC flatter models of rare events;
- read precision, recall and PR-AUC;
- compare log loss, class-weighted loss and focal loss;
- choose a threshold by expected cost;
- see how the right threshold moves when costs change.

## 67.3 Core ideas: Precision, recall, PR-AUC, three losses and a threshold chosen by cost

*Precision and recall.* Of the transactions the model flags, precision is the share that are fraud; of the frauds, recall is the share flagged. A random score's precision equals the fraud rate.

**PR-AUC.** The area under the precision-recall curve, also called average precision: precision at each threshold, weighted by the frauds that threshold adds, so a random score's PR-AUC equals the fraud rate.

*Why ROC-AUC flatters.* ROC-AUC is the chance a random fraud outscores a random honest transaction. With 50,000 easy honest transactions, a model can score 0.998 while about three quarters of what it flags at its cheapest threshold is honest.

*Losses.* Log loss trains well-calibrated probabilities. Weighting frauds more makes the model care about them but pushes every score up. Focal loss shrinks the loss on easy, confident examples so training concentrates on hard ones.

**Focal loss.** A training loss that multiplies each example's log loss by the chance of being wrong raised to a power gamma, so easy, confident examples count for little.

*Threshold by cost.* The default 0.5 is almost never right for rare events.

**Expected-cost threshold.** The score cut-off with the lowest total of fraud missed below it and friction cost for the honest transactions above it, found by sorting the test transactions by score and trying every cut-off.

Figure 67.1 prices six thresholds and the choice to allow everything. Each row gives the accuracy in %, the number of the 103 frauds caught and a bar for the total cost in shillings.

![Seven rows, one for allowing everything and one for each threshold from 0.9 down to 0.01, give accuracy, frauds caught and total cost as a bar. Accuracy stays between 98.73% and 99.85%. Total cost is 6,173,000 at 0.9, 4,997,800 at 0.5, 3,713,700 at 0.3, 1,424,100 at 0.1, 237,800 at 0.03, 354,000 at 0.01 shillings, against 7,396,600 for allowing everything. Threshold 0.03 is the cheapest of these and is marked. Of 103 frauds, allowing everything catches none and the thresholds from 0.9 down catch 24, 32, 43, 63, 97, 102. Each bar is split into fraud missed and honest payments flagged at 500 shillings each. At 0.01 most of the cost is honest payments flagged: 690 of them cost 345,000.](../images/ch67-figure-67-1.svg)

**Figure 67.1.** Accuracy hardly moves from row to row, while total cost falls to 237,800 at a threshold of 0.03 and rises again at 0.01. Trying every cut-off, not only these six, finds 234,800, also at about 0.03. Source: lab ch67_fraud_metrics, `python -m labs.ch67_fraud_metrics.metrics_lab`, default seed.

*Takeaway.* Judge a fraud model by precision, recall and total cost, train it with log loss, and set the threshold by expected cost instead of the default 0.5.

## 67.4 Worked example: A threshold of 0.03 costs 237,800 where 0.5 costs 4,997,800

The plain model on the test days is priced at two thresholds in Table 67.1, with friction 500 per honest transaction flagged.

**Table 67.1.** The plain model at two thresholds

| Threshold | Frauds caught | Fraud missed | Honest flagged × 500 | Total cost |
| --- | --- | --- | --- | --- |
| 0.5 | 32 of 103 | 4,991,300 | 13 × 500 = 6,500 | 4,997,800 |
| 0.03 | 97 of 103 | 94,800 | 286 × 500 = 143,000 | 237,800 |

*Steps to check the table.*

1. At 0.5 the model catches 32 of 103 frauds, so the 71 it misses are worth 4,991,300; 13 honest flagged at 500 make 6,500.
2. At 0.03 it catches 97, so 6 are missed, worth 94,800; 286 honest flagged at 500 make 143,000.
3. Add fraud missed and friction in each row: 4,991,300 + 6,500 = 4,997,800 and 94,800 + 143,000 = 237,800.

Flagging 273 more honest transactions costs 136,500 and saves 4.9 million of fraud.

*Try it with.* Keep the 0.03 row but price each honest flag at 1,000. What is the total cost, and does 0.03 still beat 0.5?

## 67.5 Trade-offs in practice: One number or several, weighting, calibration and moving thresholds

- *One number or several.* PR-AUC compares models; expected cost at a threshold decides deployment; per-type recall shows who is protected. Choose PR-AUC when ranking candidate models; choose expected cost when deciding whether to ship.
- *Weighting.* Mild weighting can help; heavy weighting hurts ranking and calibration.
- *Calibrated scores.* Plain log loss gives scores that can be read as probabilities, so a threshold has a meaning; weighted losses need recalibrating ([Chapter 70](ch:70)).
- *Fixed or moving thresholds.* Costs and fraud rates change; re-tune the threshold before retraining. Re-tune now when the cost of a check or the fraud rate has moved; keep the threshold when neither has changed.

## 67.6 Common mistakes: Four ways to flatter a fraud model

- *Reporting accuracy.* It measures the honest majority.
- *Trusting ROC-AUC alone.* It hides false alarms among many easy negatives.
- *Thresholding at 0.5.* It catches a third of the fraud here.
- *Comparing models on 100 frauds without error bars.* Small differences are noise ([Chapter 73](ch:73)).

## 67.7 The lab: Metrics, losses and a threshold

*Goal.* Train on days 0 to 29 and test on days 30 to 44; compare accuracy, ROC-AUC and PR-AUC; train with three losses; find the cheapest threshold.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch67_fraud_metrics/metrics_lab.py`; the model and metrics are in `labs/fraud/model.py`. Logistic regression is trained by stochastic gradient descent with a fixed seed.

PR-AUC and the cheapest threshold. Equal scores share one threshold, and the lab ranks by the model's linear score, because the probabilities of very likely frauds round to exactly 1.0 and would lose their order:

```python
def pr_auc(y, s):
    """Average precision: precision at each threshold, weighted by the frauds
    that threshold adds. Equal scores share one threshold, so the result does
    not depend on how ties happen to be ordered."""
    order = sorted(range(len(s)), key=lambda i: -s[i])
    hits, positives, ap, k = 0, sum(y), 0.0, 0
    while k < len(order):
        j = k
        while j < len(order) and s[order[j]] == s[order[k]]:
            j += 1
        new = sum(y[i] for i in order[k:j])
        hits += new
        ap += new * hits / j
        k = j
    return ap / positives if positives else 0.0
```

```python
def best_cost(y, s, amounts, friction=500, recover=1):
    """Expected cost at the cheapest threshold: missed fraud costs its amount;
    a flagged honest transaction costs `friction` (a call, a delay, an angry
    customer). Returns (cost, threshold, caught, flagged honest)."""
    order = sorted(range(len(s)), key=lambda i: -s[i])
    missed = sum(a for t, a in zip(y, amounts) if t)
    best = (missed, 1.0, 0, 0)
    caught = fp = 0
    for k, i in enumerate(order):
        if y[i]:
            missed -= amounts[i] * recover
            caught += 1
        else:
            fp += 1
        cost = missed + fp * friction
        if cost < best[0] and (k + 1 == len(order) or s[order[k + 1]] != s[i]):
            best = (cost, s[i], caught, fp)
    return best
```

*Steps.*

1. Run `python -m labs.ch67_fraud_metrics.metrics_lab`.
2. Compare the accuracies and the two AUCs; compare the three losses; find the cheapest of the six thresholds.
3. Make false alarms dearer and weight frauds less: `--friction 2000 --pos-weight 10`.

*Results to expect.* Table 67.2 gives the results (from the lab, default seed).

**Table 67.2.** Lab results: metrics, losses and thresholds

| Run | Result |
| --- | --- |
| Part A, allow everything | accuracy 99.81% |
| Part A, model at 0.5 | accuracy 99.85% |
| Part A, model | ROC-AUC 0.9981; PR-AUC 0.561; random PR-AUC 0.0019 |
| Part B, log loss | PR-AUC 0.561; best cost 234,800 at 0.030 |
| Part B, weighted loss (50) | PR-AUC 0.506; best cost 233,000 at 0.099 |
| Part B, focal loss | PR-AUC 0.536; best cost 261,300 at 0.147 |
| Part C, thresholds 0.01 / 0.03 / 0.1 / 0.3 / 0.5 / 0.9 | cost 354,000 / 237,800 / 1,424,100 / 3,713,700 / 4,997,800 / 6,173,000 |
| `--friction 2000 --pos-weight 10` | log: 654,800 at 0.030; weighted (10): PR-AUC 0.592, 672,900 at 0.237; focal 760,800 |

Accuracy cannot tell the model from doing nothing; PR-AUC shows it is useful but far from perfect. The losses rank about equally and differ mostly in where their best threshold lies, so the threshold must be chosen by cost.

*When your result differs.* The scores and the test days use a fixed seed, so Table 67.2 must match exactly. If it differs, check that you left `--friction` and `--pos-weight` at their defaults; only the last row changes them.

*Limits of the lab.* The model is a small logistic regression on generated data, and only 103 test frauds stand behind each number. The cheapest threshold is chosen on the same days it is priced on, so 234,800 is a little flattering. Scams are also slightly too easy here (section 66.7): with the right phones, PR-AUC would be 0.537, not 0.561, and the best cost 259,600. The lab does not measure uncertainty ([Chapter 73](ch:73)) and has no real customers.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say what a PR-AUC of 0.561 means here.
- [ ] I can redo the worked example's costs.
- [ ] I can say why the weighted model's best threshold is higher.

## 67.8 Exercises and review questions: Recall the metrics, compute a cost, extend the lab

The answers are under Chapter 67 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Why is accuracy useless for fraud?
2. What does PR-AUC measure that ROC-AUC hides?
3. How do you choose a threshold?

*Apply*

4. At some threshold a model flags 400 transactions and catches 90 of the 103 frauds; the 13 it misses are worth 600,000 in all. With friction 500 per honest transaction flagged, what is the total cost?

*Extend the lab*

5. Weight frauds 1, 10, 50 and 200 times. How do PR-AUC and best cost change?
6. Train focal loss with gamma 0, 1, 2 and 5. Which ranks best?
7. Find the best threshold when a false alarm costs 100, 500 and 2,000.

*Diagnose*

8. A team reports a ROC-AUC of 0.998, uses the default threshold of 0.5 and tells the business the model catches nearly all fraud. Find the error.

*Interview question*

9. "Which metrics and loss would you use for a fraud model where fraud is 0.2% of transactions, and how would you set its threshold?"

*Write your own*

10. Invent a warning score for something rare in your clinic, shop or school, such as expired packs among 1,000 on a shelf. For two cut-offs, count the packs caught and the false alarms. Give accuracy, precision, recall and total cost for each, and say which cut-off you would use.

## 67.9 Design record: A decision record for the fraud metrics

The threshold in Table 67.3 rests on one comparison: 237,800 at 0.03 against 4,997,800 at 0.5. It holds while a false alarm costs 500, so agree your own friction price before you fill in the template in Appendix A.

**Table 67.3.** Decision record for the fraud metrics

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Headline metric | PR-AUC with expected cost, never accuracy | Allowing everything is 99.81% accurate and the model 99.85%; ROC-AUC 0.9981; PR-AUC 0.561 against 0.0019 for a random score (from the lab) | The fraud rate changes a great deal |
| Loss | Plain log loss | PR-AUC 0.561 and best cost 234,800, against 0.506 and 233,000 weighted by 50 and 0.536 and 261,300 with focal loss (from the lab); weights of 1, 10, 50 and 200 give PR-AUC 0.561, 0.592, 0.506 and 0.325 (from the answer-key extensions) | A model's scores are recalibrated ([Chapter 70](ch:70)) |
| Threshold | The expected-cost threshold, 0.03 | Cost 237,800 against 4,997,800 at 0.5 (from the lab) | Costs or fraud rates change |
| Friction price | Re-tune the threshold when it changes | At 100, 500 and 2,000 the best threshold is 0.014, 0.030 and 0.030 and the cost 60,400, 234,800 and 654,800 (from the answer-key extensions) | The measured cost of a check changes |
| Comparison | Report intervals, not single numbers | Only 103 test frauds, so small differences are noise ([Chapter 73](ch:73)) | More frauds are labelled |

## 67.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Report metrics by fraud type and by customer group ([Chapter 73](ch:73)) as well as overall, because a model can serve takeovers well and scams badly. Fix the test period and the threshold rule before comparing models, or the comparison rewards luck. Show risk staff the whole cost curve, so that they can see what moving the threshold buys. Record who set the friction price, and when. Keep the loss simple and spend effort on the data and the threshold, which move the cost far more.

*Review checklist.*

- Are precision, recall and PR-AUC reported, and accuracy left out?
- Is the threshold chosen by expected cost on held-out data?
- Is each metric reported by fraud type?
- Is the friction price written down, with its owner?
- If frauds are weighted, are the scores recalibrated?
- Do comparisons carry error bars?

*Failure stories.* At a 0.5 threshold the lab's model catches 32 of 103 frauds and costs 4,997,800, against 237,800 at 0.03 (from the lab, default seed).

*Last checked.* December 2026. The authors, titles, venues and years of the three cited papers were checked; their texts were not reread, so check any page before quoting it.

*Further reading.* Takaya Saito and Marc Rehmsmeier, "The Precision-Recall Plot Is More Informative than the ROC Plot When Evaluating Binary Classifiers on Imbalanced Datasets", PLOS ONE 10(3), 2015. [Chapter 66](ch:66) sets the costs and Chapter 73 covers uncertainty.

## 67.11 Summary: Judge by precision, recall and cost, train with log loss and set the threshold by expected cost

- Report precision, recall and PR-AUC, by fraud type; never accuracy.
- Train with log loss, perhaps mildly weighted or focal; calibrate if you weight.
- Choose the threshold by expected cost, and move it when costs change.

Further reading: Takaya Saito and Marc Rehmsmeier, "The Precision-Recall Plot Is More Informative than the ROC Plot When Evaluating Binary Classifiers on Imbalanced Datasets", PLOS ONE 10(3), 2015. Tsung-Yi Lin and others, "Focal Loss for Dense Object Detection", ICCV 2017. Charles Elkan, "The Foundations of Cost-Sensitive Learning", IJCAI 2001.
