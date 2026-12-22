---
title: "Baselines, calibration and error analysis"
description: "A score of 0.561 that answers none of the risk manager's questions. Compare, calibrate and read the misses, then test it in a lab you run yourself."
chapter: 70
part: 7
needs: [67, 68, 69]
read_minutes: 60
lab_minutes: 60
updated: 2026-12-22
---

*Needs: Chapters [67](ch:67) to [69](ch:69). You will meet: baseline scorer, calibrated score, Brier score, Platt scaling. Time: about 1 hour to read, 1 hour for the lab.*

![An older woman in a jacket leans over an office table and points at the first of three piles of cards. Behind the table a young analyst holds a single slip and looks at the piles, unsure.](../images/ch70-opening.svg)

**Opening picture.** The analyst brings one score. The risk manager has three questions, and each pile of cards needs its own answer.

## 70.1 The problem: A score of 0.561 that answers none of the risk manager's questions

The fraud team now has a model with PR-AUC 0.561 on held-out days. The risk manager asks three questions the number does not answer. Is it better than the rules the analysts already run? When it says a transaction is 30% likely to be fraud, is that true? And which frauds does it miss, and which honest customers does it stop?

This chapter answers each one with a measurement: a baseline, a calibration check and an error analysis. The question: is the score better than the rules, true as a probability, and honest about who it misses?

## 70.2 Learning goals: Compare, calibrate and read the misses

By the end of this chapter you will be able to:

- compare a model with simple baselines at each one's own best threshold;
- check whether scores are probabilities with a reliability table, expected counts and the Brier score;
- recalibrate scores with Platt scaling fitted on later data;
- explain why calibration changes what scores mean but not how they rank;
- break results down by kind of fraud and kind of transaction, and read the misses one by one.

## 70.3 Core ideas: Baselines, calibration, Platt scaling and error analysis

**Baseline scorer.** A simple scorer that a model must beat to be worth its cost. A model is worth its cost only if it beats what is already there. The fairest baselines are the analysts' rules and the single strongest signal, each judged at its own cheapest threshold on the same held-out days. The comparison is then about ranking and not about one badly chosen cut-off.

**Calibrated score.** A score is calibrated when, of the transactions scored about p, a share p turn out to be fraud. Calibration matters whenever the number itself is used: an investigator queue sized by expected frauds, a threshold set from costs ([Chapter 67](ch:67)), a loss reserve. Three checks: group scores into bands and compare each band's mean score with its fraud rate; compare the sum of all scores with the number of frauds; and compute the Brier score.

**Brier score.** The mean squared gap between each score and its outcome (1 for fraud, 0 for honest); the lower it is, the closer the scores are to the truth.

**Platt scaling.** Training with a weighted loss (Chapter 67) tells the model fraud is 50 times commoner than it is, so its scores are far too high. Platt scaling fits two numbers, a and b, so that sigmoid(a·z + b) matches outcomes on data the model did not train on, where z is the model's linear score. The function is increasing, so the order of transactions, and every ranking metric, stays the same.

Figure 70.1 shows the same model before and after Platt scaling. For each band of scores, one bar is the mean score and the other the share of transactions that was fraud, both from 0 to 1.

![Two bar charts side by side, one for the model with a weighted loss and one for the same model after Platt scaling. In each of three score bands one bar is the mean score and the bar beside it the share that turned out to be fraud. Weighted loss: for scores of 0.01 to 0.05 the mean score is 0.024 and the fraud rate 0.000; for scores of 0.05 to 0.2 the mean score is 0.117 and the fraud rate 0.042; for scores of 0.2 to 1 the mean score is 0.813 and the fraud rate 0.222; all scores add up to 180.1 expected frauds and 49 happened. After Platt scaling: for scores of 0.01 to 0.05 the mean score is 0.018 and the fraud rate 0.088; for scores of 0.05 to 0.2 the mean score is 0.087 and the fraud rate 0.088; for scores of 0.2 to 1 the mean score is 0.669 and the fraud rate 0.525; all scores add up to 46.7 expected frauds and 49 happened.](../images/ch70-figure-70-1.svg)

**Figure 70.1.** Before scaling, the model expects 180.1 frauds and 49 happen; after Platt scaling the total is close, at 46.7, but two of the three bands still miss. Scores of 0.01 to 0.05 are about five times too low even after scaling. Scores below 0.01 are left out of the bars. Source: lab ch70_fraud_baselines, `python -m labs.ch70_fraud_baselines.baseline_lab`, default seed.

*Error analysis.* Averages hide who the model fails. Slice results by fraud kind, channel and customer group, then read the misses and the false alarms individually: they show which feature is missing.

*Takeaway.* Beat a simple baseline, check that scores match fraud rates before using them as numbers, and read the misses by slice to find the missing feature.

## 70.4 Worked example: Before scaling the model expected nearly four times the frauds that happened

Here is the weighted-loss model on days 38 to 44, before and after Platt scaling fitted on days 30 to 37 (49 frauds happened), in Table 70.1.

**Table 70.1.** Weighted and Platt-scaled scores by score band

| Score band | Weighted: transactions, mean score, fraud rate | After Platt: transactions, mean score, fraud rate |
| --- | --- | --- |
| 0.20 to 1 | 212, 0.813, 0.222 | 40, 0.669, 0.525 |
| 0.05 to 0.20 | 48, 0.117, 0.042 | 34, 0.087, 0.088 |
| 0.01 to 0.05 | 68, 0.024, 0.000 | 284, 0.018, 0.088 |
| Sum of scores | 180.1 | 46.7 |

Before scaling, the model expected nearly four times the frauds that happened. After scaling, the total is close, but only because errors cancel. The 284 scores from 0.01 to 0.05 add up to about 5 expected frauds and 25 happened, about half of the 49; the top band and the scores below 0.01 expected more frauds than happened. Two numbers, a and b, cannot repair every band, so check the bands as well as the total.

*Steps to check the table.*

1. Weighted scores add up to 180.1 expected frauds and 49 happened, so the model expected 180.1 / 49 = 3.7 times as many as happened, nearly four times.
2. After Platt scaling the sum is 46.7, which is 2.3 short of 49.
3. In the top band the mean score fell from 0.813 to 0.669 and the fraud rate is 0.525 on 40 transactions, so the band is still imperfect but far closer.

*Try it with.* The plain-loss model expects 43.1 frauds when 49 happened. Is it over- or understating, and by what share of 49?

## 70.5 Trade-offs in practice: Scaling method, calibration data, rules and slice size

- *Platt or isotonic scaling.* Platt fits two numbers and needs little data; isotonic regression fits any increasing curve and needs many frauds to avoid overfitting. Choose Platt scaling when labelled frauds are few; choose isotonic when thousands of frauds are available.
- *Calibration data.* It must come after the training days and before the test days; using the test days to calibrate makes the check meaningless.
- *Rules beside the model.* A rule the model cannot learn yet (a new scam pattern) is worth keeping; a rule for a signal the model already uses only adds false alarms. Keep the rule when a new pattern has too few labels to learn; drop it when the model already scores that signal.
- *Slice size.* A slice with ten frauds cannot show a difference of a few points; report counts, not just percentages.

## 70.6 Common mistakes: Five ways to trust a score too soon

- *No baseline.* "PR-AUC 0.561" means nothing until the rules' figure sits beside it.
- *A baseline at a bad threshold.* Judge each scorer at its own best threshold.
- *Reading weighted scores as probabilities.* Recalibrate before anyone uses the number.
- *Ranking by rounded probabilities.* Very likely frauds round to exactly 1.0 and lose their order; rank by the linear score.
- *Only averages.* A model can be excellent on takeovers and poor on small scams.

## 70.7 The lab: Baselines, calibration and slices

*Goal.* Compare the model with two baselines, check and fix the calibration of a weighted model, and find whom the model fails.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch70_fraud_baselines/baseline_lab.py`. The models train on days 0 to 29 and are tested on days 30 to 44, as in [Chapter 67](ch:67). The rules flag a transaction within a day of a subscriber identity module (SIM) swap, from a new device, or to a new recipient for over three times the sender's usual amount.

Platt scaling, fitted by Newton's method on the model's linear score:

```python
def platt(z, y, steps=30):
    """Fit p = sigmoid(a * z + b) to held-out labels, where z is the model's
    linear score: Newton's method, halving the step whenever it would make the
    log loss worse. Returns the calibrating function."""
    a, b = 1.0, 0.0
    loss = _log_loss(z, y, a, b)
    for _ in range(steps):
        ga = gb = haa = hab = hbb = 0.0
        for zi, t in zip(z, y):
            q = smooth_sigmoid(a * zi + b)
            w = q * (1 - q)
            ga += (q - t) * zi
            gb += q - t
            haa += w * zi * zi
            hab += w * zi
            hbb += w
        det = haa * hbb - hab * hab
        if det <= 0:
            break
        da, db = (hbb * ga - hab * gb) / det, (haa * gb - hab * ga) / det
        step = 1.0
        while step > 1e-4:
            new = _log_loss(z, y, a - step * da, b - step * db)
            if new < loss:
                a, b, loss = a - step * da, b - step * db, new
                break
            step /= 2
        else:
            break
    return lambda zs: [smooth_sigmoid(a * zi + b) for zi in zs]
```

*Steps.*

1. Run `python -m labs.ch70_fraud_baselines.baseline_lab`.
2. Part A: compare the three scorers' PR-AUC and cost.
3. Part B: compare expected and actual frauds, and the Brier score, before and after Platt scaling.
4. Part C: read which frauds are caught and which honest transactions are flagged.
5. Make friction dearer and calibrate on fewer days: `--friction 2000 --split-day 35`.

*Results to expect.* Table 70.2 gives the results (from the lab, default seed).

**Table 70.2.** Lab results: baselines, calibration and slices

| Run | Result |
| --- | --- |
| Part A, rules | PR-AUC 0.055; 86 caught, 1,229 honest flagged; cost 1,509,800 |
| Part A, amount against usual only | PR-AUC 0.020; 69 caught, 3,890 honest flagged; cost 2,970,700 |
| Part A, logistic regression | PR-AUC 0.561; 97 caught, 280 honest flagged; cost 234,800 |
| Part B, plain log loss | expects 43.1 frauds, 49 happened; Brier 0.00127; PR-AUC 0.564 |
| Part B, weighted loss | expects 180.1; Brier 0.00445; PR-AUC 0.523 |
| Part B, weighted, then Platt | expects 46.7; Brier 0.00145; PR-AUC 0.523 |
| Part C, at threshold 0.030 | takeovers 32 of 32; scams 65 of 71; person to person 87 of 93; cash-outs 10 of 10; 280 honest flagged, 245 of them to a new recipient |
| `--friction 2000 --split-day 35` | rules cost 3,353,300, model 654,800; days 35 to 44: plain expects 57.9, weighted 262.9, after Platt 64.4; 64 happened |

The model costs about a sixth of what the rules cost. Platt scaling brings the weighted model's expected frauds from 180.1 to 46.7 without changing its PR-AUC. The misses are all scams, and the false alarms are mostly transfers to new recipients: the model struggles to tell a scam payment from an honest first payment.

*When your result differs.* The scores and slices use a fixed seed, so Table 70.2 must match exactly. If Part B differs, check that you left `--split-day` at its default; only the last row changes `--friction` and `--split-day`.

*Limits of the lab.* The model is a small logistic regression on generated data and 49 frauds stand behind each calibration check. The lab has no real investigators, no drifting fraud rate and no regulator.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say why the rules flag so many honest transactions.
- [ ] I can say why Platt scaling leaves PR-AUC unchanged.
- [ ] I can say what the misses have in common.

## 70.8 Exercises and review questions: Recall the checks, size the overstatement, extend the lab

The answers are under Chapter 70 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Why compare a model with baselines, and at what threshold?
2. What does it mean for a score to be calibrated, and how do you check it?
3. Why can Platt scaling not change PR-AUC?

*Apply*

4. On days 38 to 44 the weighted model's scores add up to 180.1 expected frauds and 49 happened. By how many is it too high, and how many times the real count is that?

*Extend the lab*

5. Print the reliability bands for the weighted model before and after Platt scaling. Which bands improve?
6. Add a rule on top of the model that always flags a transaction within a day of a SIM swap. Does the cost fall?
7. List the frauds the model misses, with their amount, amount against usual, recipient and recipient's account age. What feature might catch them?

*Diagnose*

8. A team trains the fraud model with a weight of 50 on fraud, then adds up its scores for days 38 to 44 and treats the total, 180.1, as the expected number of frauds. 49 happened. Find the error.

*Interview question*

9. "Your new fraud model beats the old rules offline. How do you convince the risk team, and what do you check before anyone treats its scores as probabilities?"

*Write your own*

10. Before ten events you can check, such as deliveries to your shop, write the chance that each will go wrong. Afterwards compare the sum of your chances with the number that did. Work out your Brier score, and the score of always giving the usual rate. Did you beat it?

## 70.9 Design record: A decision record for judging the model

The artefact here is a decision record (template in Appendix A). Table 70.3 fills one from the lab results and the answer-key extensions.

**Table 70.3.** Decision record for judging the model

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Baseline | Judge every scorer at its own cheapest threshold on the same held-out days | The rules cost 1,509,800 and the model 234,800 (from the lab) | The analysts change the rules |
| Calibration | Fit Platt scaling on days after training and before testing | The weighted model expected 180.1 frauds against 49; after scaling, 46.7 (from the lab) | The loss weights change |
| Rule beside the model | Do not add an always-flag rule after a SIM swap | The cost rises from 234,800 to 251,800 (from the answer-key extensions) | A scam pattern appears that the model cannot learn |
| Error analysis | Report counts by fraud kind and read every miss | The 6 misses were all scams to new recipients; no takeover was missed (from the lab) | A new kind of fraud appears |

Now do the same for your own system.

## 70.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Rules and models run side by side for months, so keep the baseline's figures on the same held-out days each time the model is retrained. Calibration drifts when the fraud rate changes, so refit the scaling on recent matured labels and watch the expected count against the real one. Print the number of frauds beside every slice. Calibrated scores are also what an investigator queue and a loss reserve are sized from, so a miscalibrated model costs money before anyone looks at a ranking metric.

*Review checklist.*

- Is the model compared with the current rules at each one's own cheapest threshold?
- Is calibration fitted on days after training and before testing?
- Are expected and actual frauds compared, and the Brier score reported?
- Are results sliced by fraud kind and channel, with counts?
- Has someone read the misses and the false alarms one by one?
- Does the cost of any rule kept beside the model pay for its friction?

*Failure stories.* In the lab, the weighted model's scores added up to 180.1 expected frauds on days 38 to 44, when 49 happened (from the lab, default seed). Anyone sizing an investigator queue from them would have staffed for nearly four times the work. Source: the lab, not an outside incident.

*Further reading.* John C. Platt, "Probabilistic Outputs for Support Vector Machines and Comparisons to Regularized Likelihood Methods", in A. Smola, P. Bartlett, B. Schölkopf and D. Schuurmans (eds.), *Advances in Large Margin Classifiers*, MIT Press, 2000, pages 61 to 74. Alexandru Niculescu-Mizil and Rich Caruana, "Predicting Good Probabilities with Supervised Learning", ICML 2005. [Chapter 67](ch:67) sets the cost of a threshold and [Chapter 71](ch:71) turns these checks into promotion rules.

## 70.11 Summary: Beat a baseline, check calibration and read the misses

- Beat a baseline, each at its own best threshold, before claiming a model works.
- Check calibration with bands, expected counts and the Brier score; recalibrate on later data.
- Slice results and read the misses; they point to the next feature.
