# Part 7: Capstone: designing an ML system (mobile-money fraud detection)

This part follows one machine-learning system from the problem to production: deciding, while the customer waits, whether a mobile-money transfer is fraud.

![An investigator leans over a table covered with rows of blank slips that all look alike. A magnifying glass rests over one orange slip with a cut corner. A phone lies beside the slips.](../figures/illustrations/out/part7.svg)

**Opening picture.** Nearly every slip is honest. The odd one must be found while the customer waits, and stopping the wrong one costs money too.

*The problem.* Fraud is rare, its truth arrives days late, and a wrong decision costs money either way.

*The ordering principle.* The chapters follow the life of the system: the problem, metrics, data, validation, baselines, the training pipeline, features, measurement, integration, monitoring and serving. Read them in order.

*The map.*

| Chapters | What they cover |
| --- | --- |
| 66 to 68 | Define the problem, choose metrics, build the dataset |
| 69 to 71 | Validate, set baselines, build the training pipeline |
| 72, 73 | Features and measuring with uncertainty |
| 74 to 76 | Integrate safely, monitor and retrain, serve at scale |

All the labs share the code in `labs/fraud`: 60 days of a seeded network with 3,200 ordinary customers, 400 agents, 40 mule accounts, and takeovers and scams that are reported days late. Most labs finish in about a minute; the longest takes about two.

*At the end of this part* you can take a model from a stated decision to a monitored service.

## Chapter 66: Defining the fraud problem

*Needs: Chapters 1 and 44. You will meet: friction cost, label delay. Time: about 1.5 hours to read, 1 hour for the lab.*

![On a street of small shops a woman stares in alarm at her phone, whose screen shows a cross. In front, a man in a jacket walks away from her, looking at a SIM card held between his fingers.](../figures/illustrations/out/66.svg)

**Opening picture.** Her phone has gone silent because her number now works in a stranger’s phone. The next transfer will look like hers.

### 66.1 The problem: Decide in 200 ms whether a transfer is fraud, and learn the truth days later

A mobile-money service moves millions of shillings a day between customers, merchants and agents. Two kinds of fraud cost it and its customers. In an account takeover, a criminal swaps the victim's subscriber identity module (SIM) card and empties the wallet within hours. In a scam, a victim is talked into sending money to a criminal's account. The service wants a system that stops fraud without making honest customers wait or call in.

Before anyone trains a model, the team has to settle what is decided, when, with which actions and at what cost for each mistake. And since a wrong decision looks like a right one at first, how will anyone know which it was?

### 66.2 Learning goals: State the problem as a decision, price its mistakes and plan for late labels

By the end of this chapter you will be able to:

- state a machine learning (ML) problem as a decision, with a time budget and a set of actions;
- put a cost on each kind of mistake and compare policies by total cost;
- explain why some fraud cannot be stopped by checking the customer;
- describe how labels arrive, and how late;
- choose success measures before choosing a model.

### 66.3 Core ideas: The decision, its costs, who is checked and when labels arrive

*The decision.* For every transfer, cash-out and payment, choose an action before the money moves, within the 200 ms or so that the payment allows. The actions are: allow, hold for a check (a call or a personal identification number (PIN) prompt), warn and delay, or block.

Figure 66.1 sets those 200 ms beside the days it takes to learn the truth.

![A phone sends a transfer to the fraud check, which has about 200 milliseconds to choose one of four actions before the money moves: allow, hold for a check, warn and delay, or block. Below, a time line in days. A typical takeover has no label until it is reported 2.0 days after the transaction, and a typical scam none until 8.2 days after it.](../figures/part7/figure_66_1.svg)

**Figure 66.1.** The service has about 200 milliseconds to choose one of four actions, but half of all takeovers take more than 2.0 days to be reported and half of all scams more than 8.2 days. Until a report arrives, a fraud that was allowed looks like any honest payment. Source: lab ch66_fraud_problem, `python -m labs.ch66_fraud_problem.problem_lab`, default seed.


*Costs.* A missed fraud costs its amount. A block that is wrong costs more than a check. Policies are compared by total cost, not by how much fraud they catch.

**Friction cost.** The price an honest customer or agent pays when a transaction is held: an agent's time, a delayed payment, a customer who stops trusting the service.

*Who is checked.* A check stops a takeover because the real owner answers the call. It rarely stops a scam, because the victim is the one paying and will usually confirm. Scams need an action aimed at the victim: a warning and a short delay.

*Labels.* Fraud is known only when it is reported, takeovers within a few days, scams often after a week or two. Recent transactions are not yet labelled, which every later chapter must respect.

**Label delay.** The time between a fraud and its report, which is when the transaction can first be labelled as fraud: about two days for takeovers and eight for scams in the lab.

*Takeaway.* Choose an action before the money moves, compare policies by total cost, aim the check at the person who can stop the fraud, and treat recent transactions as unlabelled.

### 66.4 Worked example: A SIM-swap check saves about 7.2 million of 31.3 million

Here is the policy "check when the SIM was swapped in the last 24 hours or the device is new", priced in Table 66.1.

**Table 66.1.** Cost of the SIM-swap or new-device policy

| Item | Value |
| --- | --- |
| Fraud lost | 23,465,900 shillings (of 31,344,500 with no policy) |
| Honest transactions checked | 1,413 |
| Friction at 500 each | 706,500 |
| Total cost | 23,465,900 + 706,500 = 24,172,400 |

It saves about 7.2 million against doing nothing, about nine tenths of it from takeovers.

*Steps to check the table.*

1. Doing nothing loses 31,344,500, so the policy's saving in lost fraud is 31,344,500 − 23,465,900 = 7,878,600.
2. The 1,413 honest checks at 500 each cost 706,500 in friction.
3. The net saving is 31,344,500 − 24,172,400 = 7,172,100, about 7.2 million.

*Try it with.* Price the same policy if each check cost 200 instead of 500. What does the friction come to, and what is the total cost?

### 66.5 Trade-offs in practice: Fraud caught, friction, action strength and label delay

- *Catching fraud or bothering customers.* Every action has a price on both sides. Check more payments when checks are cheap and fraud is costly; choose fewer checks when friction drives honest customers away.
- *Soft or hard actions.* A warning costs little and stops some scams; a block stops everything and costs the most when wrong. Block a large transfer with strong signs of fraud; choose a warning when the signs are weak.
- *Speed or information.* More data improves the decision but must arrive within the payment's time budget.
- *Waiting for labels.* Training on recent data catches new tricks but includes unreported fraud labelled as honest.

### 66.6 Common mistakes: Four ways to frame a fraud problem badly

- *Starting with the model.* Without actions and costs there is no way to choose a threshold.
- *Counting fraud caught, not cost.* A policy can catch more and cost more.
- *One action for every fraud.* Checks do little against scams.
- *Ignoring report delay.* Recent fraud looks honest.

### 66.7 The lab: Describe the network and price four policies

*Goal.* Count transactions, frauds, losses and report delays in 60 days of a synthetic network; price four simple policies.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch66_fraud_problem/problem_lab.py`; the network comes from `labs/fraud/data.py`. A check stops 90% of takeovers and 30% of scams; a block stops all fraud. A check costs 500 per honest customer, a block 3,000.

The policies:

```python
def policy(name, friction=500, block_cost=3000, block_over=200_000):
    """Apply a policy to every transaction. 'verify' holds a transaction for a
    check (each honest one costs `friction`); 'block' refuses it (each honest
    one costs `block_cost`: a lost payment and an angry customer).
    Returns (fraud lost, honest transactions bothered, total cost)."""
    txns, _, rows = data.load()
    lost = bothered = cost = 0
    for x, r in zip(txns, rows):
        action = None
        if name == "block-large" and x.amount > block_over:
            action = "block"
        elif name == "verify-new-recipient" and r["new_recipient"]:
            action = "verify"
        elif name == "verify-swap-or-device" and (r["swap_24h"] or r["new_device"]):
            action = "verify"
        if x.fraud:
            stopped = STOPS[action][x.fraud_kind] if action else 0.0
            lost += x.amount * (1 - stopped)
        elif action:
            bothered += 1
            cost += friction if action == "verify" else block_cost
    return lost, int(bothered), lost + cost
```

*Steps.*

1. Run `python -m labs.ch66_fraud_problem.problem_lab`.
2. Note the fraud share and report delays; compare fraud lost, honest customers bothered and total cost for the four policies.
3. Make checks cheaper and the block threshold lower: `--friction 200 --block-over 100000`.

*Results to expect.* Table 66.2 gives the results (from the lab, default seed).

**Table 66.2.** Lab results: four policies priced

| Run | Result |
| --- | --- |
| Part A, the network | 214,932 transactions; 489 frauds (0.23%) |
| Part A, takeovers | 204 transactions, 9,056,800 shillings; reported after a median of 2.0 days |
| Part A, scams | 285 transactions, 22,287,700 shillings; reported after a median of 8.2 days |
| Part B, allow all | total cost 31,344,500 |
| Part B, block over 200,000 | 1,398 honest refused; total 27,980,100 |
| Part B, check new recipients | 37,036 honest checked; total 38,327,830 |
| Part B, check SIM swap or new device | 1,413 honest checked; total 24,172,400 |
| `--friction 200 --block-over 100000` | block: 6,960 refused, 35,863,300; new recipients: 27,217,030; swap or device: 23,748,500 |

The policy that stops the most fraud costs the most; the cheapest one leaves scams, the larger loss, almost untouched.

*When your result differs.* The network and its report delays use a fixed seed, so Table 66.2 must match exactly. If it differs, check that you left `--friction` and `--block-over` at their defaults; only the last row changes them.

*Limits of the lab.* The transactions are generated, the fraud patterns are two simple ones and the stop rates are assumed. Scams are slightly too easy to catch: 35 of the 285 look like payments from a new device, because the generator gives a victim who later changed phone the later one. With the right phones, the SIM-swap or new-device check would save about 6.4 million, not 7.2 (`solutions/ch66_fraud_problem/extensions.py`). The lab has no real customers, no model and no regulator asking for reasons.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say why checking new recipients costs more than doing nothing at 500 a check.
- [ ] I can say why checks stop takeovers but not scams.
- [ ] I can say what the report delays mean for training.

### 66.8 Exercises and review questions: Recall the framing, price a policy, extend the lab

The answers are under Chapter 66 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What decision does the fraud system make, and when?
2. What does each kind of mistake cost?
3. How and when do labels arrive?

*Apply*

4. A policy checks 2,000 honest transactions at 300 each and leaves 25,000,000 of fraud lost. What is its total cost, and does it beat allowing everything (31,344,500)?

*Extend the lab*

5. Below what cost per check does checking every new recipient pay?
6. Warn and delay transfers to new recipients over three times the sender's usual amount, assuming half of scam victims stop. What does it cost?
7. Of the frauds in the 7 and 14 days before day 30, how many had been reported by day 30?

*Diagnose*

8. A team scores a new policy on the transactions of the last 14 days, counts the frauds already reported, and concludes that scams have become rare. Find the error.

*Interview question*

9. "Frame a fraud-detection system for a mobile-money service before choosing any model."

*Write your own*

10. Pick a loss at a place you know, such as shop goods taken on credit and never paid for. Price three policies for one month: no check, check everyone, check some. Count the loss left and the honest people delayed, then choose one with its total cost.

### 66.9 Design record: A decision record for the fraud problem

Table 66.3 keeps one choice for each kind of fraud, because the SIM-swap check saves 7.2 million and still leaves scams almost untouched. To write your own (template in Appendix A), start from your losses by kind of fraud and what a check costs you.

**Table 66.3.** Decision record for the fraud problem

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Action against takeovers | Check when the SIM was swapped in the last 24 hours or the device is new | 1,413 honest transactions checked, total cost 24,172,400 against 31,344,500 for allowing everything (from the lab) | Criminals stop needing a SIM swap |
| Action against scams | Warn and delay transfers to new recipients over three times the sender's usual amount | Total cost 22,915,320 at 200 a check, cheaper than any lab policy (from the answer-key extensions) | The share of scams in losses changes |
| Check price | Check every new recipient only below 311 shillings a check | At 500 a check it bothers 37,036 honest customers and costs 38,327,830 (from the lab and the answer-key extensions) | The true cost of a check is measured |
| Success measure | Total cost, not fraud caught | Blocking over 200,000 stops 7.6 million of fraud and still costs 27,980,100 (from the lab) | Costs or actions change |
| Labels | Treat recent transactions as unlabelled until their reports arrive | Of 37 scam transactions in the 7 days before day 30, 7 had been reported by day 30 (from the answer-key extensions) | The report delay shortens |

### 66.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* A real service has more actions than four: step-up checks by short message service (SMS), a call from an agent, a limit on the daily total, a hold for review by an analyst. Each has its own price and its own delay. Fraud rules and models are reviewed by risk and compliance staff, and a regulator may ask why a customer's payment was blocked, so record the reason for every action. Keep a rule-based policy running beside any model so that the service still works when the model is down (Chapter 74). Label delay never ends: chargebacks, customer complaints and agent reports keep arriving for weeks.

*Review checklist.*

- Is the decision stated: when, how fast and with which actions?
- Does each mistake have a price, including friction?
- Is each type of fraud matched to an action that can stop it?
- Is the label delay measured for each type?
- Are success measures set before any model is chosen?
- Is the reason for each action recorded?

*Failure stories.* The lab's policy that checks every new recipient stops the most fraud and still costs 38,327,830 against 31,344,500 for doing nothing (from the lab, default seed).

*Last checked.* December 2026. The authors, title, venue and year of the cited paper were checked; its text was not reread, so check any page before quoting it.

*Further reading.* D. Sculley and others, "Hidden Technical Debt in Machine Learning Systems", NIPS 2015. Chapter 44 covers the stages of an ML system and Chapter 74 covers fallbacks.

### 66.11 Summary: Frame the problem as a decision with actions and costs, compare by cost and wait for labels

- State the problem as a decision with a time budget, actions and costs.
- Compare policies by total cost; match the action to the fraud.
- Know when labels arrive before you train on them.

Further reading: Chip Huyen, *Designing Machine Learning Systems*, O'Reilly, 2022, chapter 2 (framing ML problems). D. Sculley and others, "Hidden Technical Debt in Machine Learning Systems", NIPS 2015.

## Chapter 67: Metrics and loss functions

*Needs: Chapter 66. You will meet: PR-AUC, focal loss, expected-cost threshold. Time: about 1.5 hours to read, 1 hour for the lab.*

![A woman in a headwrap leans over a wide wooden tray holding hundreds of pale beans. Her fingers have found the only two bad ones, which stand out in a different colour. Behind her a man stacks sacks in the store.](../figures/illustrations/out/67.svg)

**Opening picture.** Two bad beans in a whole tray. Call every bean good and you are nearly always right, yet you have found nothing.

### 67.1 The problem: A model that is 99.85% accurate may still be worth nothing

The fraud team has a first model and a report that says it is 99.85% accurate with a ROC-AUC of 0.998. Both numbers are true, and neither says whether the model is worth deploying. Fraud is about two transactions in a thousand: almost any model is accurate, and almost any model ranks an average fraud above an average honest payment.

Which numbers would show that the model is worth deploying for the decision in Chapter 66, and where should its cut-off sit?

### 67.2 Learning goals: Choose metrics, a loss and a threshold that reflect the cost of fraud

By the end of this chapter you will be able to:

- explain why accuracy and ROC-AUC flatter models of rare events;
- read precision, recall and PR-AUC;
- compare log loss, class-weighted loss and focal loss;
- choose a threshold by expected cost;
- see how the right threshold moves when costs change.

### 67.3 Core ideas: Precision, recall, PR-AUC, three losses and a threshold chosen by cost

*Precision and recall.* Of the transactions the model flags, precision is the share that are fraud; of the frauds, recall is the share flagged. A random score's precision equals the fraud rate.

**PR-AUC.** The area under the precision-recall curve, also called average precision: precision at each threshold, weighted by the frauds that threshold adds, so a random score's PR-AUC equals the fraud rate.

*Why ROC-AUC flatters.* ROC-AUC is the chance a random fraud outscores a random honest transaction. With 50,000 easy honest transactions, a model can score 0.998 while about three quarters of what it flags at its cheapest threshold is honest.

*Losses.* Log loss trains well-calibrated probabilities. Weighting frauds more makes the model care about them but pushes every score up. Focal loss shrinks the loss on easy, confident examples so training concentrates on hard ones.

**Focal loss.** A training loss that multiplies each example's log loss by the chance of being wrong raised to a power gamma, so easy, confident examples count for little.

*Threshold by cost.* The default 0.5 is almost never right for rare events.

**Expected-cost threshold.** The score cut-off with the lowest total of fraud missed below it and friction cost for the honest transactions above it, found by sorting the test transactions by score and trying every cut-off.

Figure 67.1 prices six thresholds and the choice to allow everything. Each row gives the accuracy in %, the number of the 103 frauds caught and a bar for the total cost in shillings.

![Seven rows, one for allowing everything and one for each threshold from 0.9 down to 0.01, give accuracy, frauds caught and total cost as a bar. Accuracy stays between 98.73% and 99.85%. Total cost is 6,173,000 at 0.9, 4,997,800 at 0.5, 3,713,700 at 0.3, 1,424,100 at 0.1, 237,800 at 0.03, 354,000 at 0.01 shillings, against 7,396,600 for allowing everything. Threshold 0.03 is the cheapest of these and is marked. Of 103 frauds, allowing everything catches none and the thresholds from 0.9 down catch 24, 32, 43, 63, 97, 102. Each bar is split into fraud missed and honest payments flagged at 500 shillings each. At 0.01 most of the cost is honest payments flagged: 690 of them cost 345,000.](../figures/part7/figure_67_1.svg)

**Figure 67.1.** Accuracy hardly moves from row to row, while total cost falls to 237,800 at a threshold of 0.03 and rises again at 0.01. Trying every cut-off, not only these six, finds 234,800, also at about 0.03. Source: lab ch67_fraud_metrics, `python -m labs.ch67_fraud_metrics.metrics_lab`, default seed.

*Takeaway.* Judge a fraud model by precision, recall and total cost, train it with log loss, and set the threshold by expected cost instead of the default 0.5.

### 67.4 Worked example: A threshold of 0.03 costs 237,800 where 0.5 costs 4,997,800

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

### 67.5 Trade-offs in practice: One number or several, weighting, calibration and moving thresholds

- *One number or several.* PR-AUC compares models; expected cost at a threshold decides deployment; per-type recall shows who is protected. Choose PR-AUC when ranking candidate models; choose expected cost when deciding whether to ship.
- *Weighting.* Mild weighting can help; heavy weighting hurts ranking and calibration.
- *Calibrated scores.* Plain log loss gives scores that can be read as probabilities, so a threshold has a meaning; weighted losses need recalibrating (Chapter 70).
- *Fixed or moving thresholds.* Costs and fraud rates change; re-tune the threshold before retraining. Re-tune now when the cost of a check or the fraud rate has moved; keep the threshold when neither has changed.

### 67.6 Common mistakes: Four ways to flatter a fraud model

- *Reporting accuracy.* It measures the honest majority.
- *Trusting ROC-AUC alone.* It hides false alarms among many easy negatives.
- *Thresholding at 0.5.* It catches a third of the fraud here.
- *Comparing models on 100 frauds without error bars.* Small differences are noise (Chapter 73).

### 67.7 The lab: Metrics, losses and a threshold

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

*Limits of the lab.* The model is a small logistic regression on generated data, and only 103 test frauds stand behind each number. The cheapest threshold is chosen on the same days it is priced on, so 234,800 is a little flattering. Scams are also slightly too easy here (section 66.7): with the right phones, PR-AUC would be 0.537, not 0.561, and the best cost 259,600. The lab does not measure uncertainty (Chapter 73) and has no real customers.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say what a PR-AUC of 0.561 means here.
- [ ] I can redo the worked example's costs.
- [ ] I can say why the weighted model's best threshold is higher.

### 67.8 Exercises and review questions: Recall the metrics, compute a cost, extend the lab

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

### 67.9 Design record: A decision record for the fraud metrics

The threshold in Table 67.3 rests on one comparison: 237,800 at 0.03 against 4,997,800 at 0.5. It holds while a false alarm costs 500, so agree your own friction price before you fill in the template in Appendix A.

**Table 67.3.** Decision record for the fraud metrics

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Headline metric | PR-AUC with expected cost, never accuracy | Allowing everything is 99.81% accurate and the model 99.85%; ROC-AUC 0.9981; PR-AUC 0.561 against 0.0019 for a random score (from the lab) | The fraud rate changes a great deal |
| Loss | Plain log loss | PR-AUC 0.561 and best cost 234,800, against 0.506 and 233,000 weighted by 50 and 0.536 and 261,300 with focal loss (from the lab); weights of 1, 10, 50 and 200 give PR-AUC 0.561, 0.592, 0.506 and 0.325 (from the answer-key extensions) | A model's scores are recalibrated (Chapter 70) |
| Threshold | The expected-cost threshold, 0.03 | Cost 237,800 against 4,997,800 at 0.5 (from the lab) | Costs or fraud rates change |
| Friction price | Re-tune the threshold when it changes | At 100, 500 and 2,000 the best threshold is 0.014, 0.030 and 0.030 and the cost 60,400, 234,800 and 654,800 (from the answer-key extensions) | The measured cost of a check changes |
| Comparison | Report intervals, not single numbers | Only 103 test frauds, so small differences are noise (Chapter 73) | More frauds are labelled |

### 67.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Report metrics by fraud type and by customer group (Chapter 73) as well as overall, because a model can serve takeovers well and scams badly. Fix the test period and the threshold rule before comparing models, or the comparison rewards luck. Show risk staff the whole cost curve, so that they can see what moving the threshold buys. Record who set the friction price, and when. Keep the loss simple and spend effort on the data and the threshold, which move the cost far more.

*Review checklist.*

- Are precision, recall and PR-AUC reported, and accuracy left out?
- Is the threshold chosen by expected cost on held-out data?
- Is each metric reported by fraud type?
- Is the friction price written down, with its owner?
- If frauds are weighted, are the scores recalibrated?
- Do comparisons carry error bars?

*Failure stories.* At a 0.5 threshold the lab's model catches 32 of 103 frauds and costs 4,997,800, against 237,800 at 0.03 (from the lab, default seed).

*Last checked.* December 2026. The authors, titles, venues and years of the three cited papers were checked; their texts were not reread, so check any page before quoting it.

*Further reading.* Takaya Saito and Marc Rehmsmeier, "The Precision-Recall Plot Is More Informative than the ROC Plot When Evaluating Binary Classifiers on Imbalanced Datasets", PLOS ONE 10(3), 2015. Chapter 66 sets the costs and Chapter 73 covers uncertainty.

### 67.11 Summary: Judge by precision, recall and cost, train with log loss and set the threshold by expected cost

- Report precision, recall and PR-AUC, by fraud type; never accuracy.
- Train with log loss, perhaps mildly weighted or focal; calibrate if you weight.
- Choose the threshold by expected cost, and move it when costs change.

Further reading: Takaya Saito and Marc Rehmsmeier, "The Precision-Recall Plot Is More Informative than the ROC Plot When Evaluating Binary Classifiers on Imbalanced Datasets", PLOS ONE 10(3), 2015. Tsung-Yi Lin and others, "Focal Loss for Dense Object Detection", ICCV 2017. Charles Elkan, "The Foundations of Cost-Sensitive Learning", IJCAI 2001.

## Chapter 68: Dataset and ETL

*Needs: Chapters 10, 66 and 67. You will meet: point-in-time feature, target leakage, maturity window. Time: about 1.5 hours to read, 1 hour for the lab.*

![A man stands behind a table covered with rows of joined paper records. He holds up one page of a darker shade, taken from a gap in the rows. Its mark is at the end of the row of small boxes; on every other page the mark is near the start.](../figures/illustrations/out/68.svg)

**Opening picture.** He lifts out the one page written after the day it describes. A training set may hold only what was known that day.

### 68.1 The problem: A model that looks excellent offline and fails in production

The data team extracts sixty days of transactions, joins on customer and complaint tables, labels every transaction reported as fraud, and hands over a training set. The model trained on it looks excellent. In production it is worse than the old rules.

This chapter measures two causes. Some feature used information that did not exist when the transaction happened (leakage), and some labels were wrong because fraud had not been reported yet when the data was taken (label delay). What was known at the moment of each decision, and does the training set show only that?

### 68.2 Learning goals: Build features and labels as they were known at the time

By the end of this chapter you will be able to:

- compute features point-in-time, from what was known at the transaction;
- recognise target leakage through fields updated after the event;
- measure how a leak inflates offline results and hurts production;
- build labels as known on the training day, and leave immature labels out;
- choose how long a maturity window to use.

### 68.3 Core ideas: Point-in-time features, target leakage and a maturity window

**Point-in-time feature.** A feature computed for one transaction from only the events timestamped before it. Joining against a table as it is today (an account status, a complaint log, a customer's median over all their history) brings the future into the past.

In Figure 68.1 one feature is read from two places, and only the later one can see the complaint.

![The feature asks whether the account filed a complaint within 7 days. On a day scale from 10 to 30, a transaction happens at noon on day 20 and the account's complaint is filed on day 23. In training data built point in time, and in production on day 20, the feature looks at days 13 to 20 and reads 0. In an extract taken on day 60 it looks forward at days 20 to 27, takes in the complaint and reads 1. That forward window is marked as the leak.](../figures/part7/figure_68_1.svg)

**Figure 68.1.** A feature may look back from its transaction but never forward. The extract taken on day 60 reads 1 because it saw a complaint filed three days after the payment. Source: sections 68.3 and 68.4.


**Target leakage.** A feature that carries the answer because the fraud itself changed it: a complaint, a frozen account, a refund. Such fields make offline metrics excellent and production poor, and a model that relied on them can do worse than one that never saw them.

*Late labels.* On the day the data is taken, much of the fraud from the last week or two is still unreported and labelled honest. Training on it teaches the model that recent fraud patterns are honest.

**Maturity window.** The number of most recent days left out of training, about as long as the typical report delay, so that the labels kept are nearly final; it removes most wrong labels at the cost of fewer rows.

*Takeaway.* Compute every feature only from events before the transaction, distrust fields that the fraud itself changes, and leave the newest days out of training.

### 68.4 Worked example: A complaint feature reads 0 on day 20 in production and 1 in the extract

One transaction at noon on day 20 comes from an account that will file a fraud complaint on day 23. Table 68.1 shows what the feature "complaint within 7 days" reads in three places.

**Table 68.1.** One feature, three windows

| Feature "complaint within 7 days" | Window looked at | Value |
| --- | --- | --- |
| Point-in-time | days 13 to 20 | 0: no complaint yet |
| From the extract (day 60) | days 20 to 27 | 1: the complaint is in the table |
| In production on day 20 | days 13 to 20 | 0 |

The leaky model learns that this feature is a strong sign of fraud, then never sees it set at decision time.

*Steps to check the table.*

1. The transaction is at noon on day 20, so a point-in-time feature may look only at days 13 to 20; the complaint comes on day 23, so it reads 0.
2. The extract was taken on day 60 and looks forward from day 20 to day 27, which takes in day 23, so it reads 1.
3. Production on day 20 uses the same window as step 1, so it reads 0 again.

*Try it with.* The same account files its complaint on day 28 instead. What does each of the three windows read now?

### 68.5 Trade-offs in practice: Fresh labels, rich features, snapshots and leak fixes

- *Fresh or mature labels.* Recent data catches new tricks; mature labels are correct. A maturity window trades one for the other. Choose a short window when fraud tricks change fast; choose a long window when reports arrive slowly and wrong labels hurt more.
- *Rich or safe features.* Fields from other systems are tempting; each needs a timestamp to be joined point-in-time. Use a field when it carries a reliable event time; choose to leave it out when its time is the date of the extract.
- *Batch or event log.* Snapshots of current tables leak; an append-only event history makes point-in-time joins possible.
- *Fixing leaks.* Removing a leaky feature lowers the offline number to what production will show.

### 68.6 Common mistakes: Four ways to build a training set that lies

- *Joining current tables.* Account status today is not account status at the transaction.
- *Whole-history aggregates.* A customer's median over all time includes the future.
- *Labelling with today's knowledge only.* Recent fraud is labelled honest.
- *Celebrating a jump in offline metrics.* Check first what the new feature looks at.

### 68.7 The lab: A leak and late labels

*Goal.* Add a complaint feature computed point-in-time and from the extract, and compare offline and production PR-AUC. Then train with labels as eventually known, as known on day 30, and as known with the last 14 days left out.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch68_fraud_dataset/dataset_lab.py`. Complaints come from fraud reports and from ordinary disputes on 1% of honest transactions. Training uses days before the snapshot; testing, the days after up to day 44.

The feature, both ways:

```python
def complaint_7d(leaky, seed=68):
    """1 if the sender's account has a complaint on file within 7 days of the
    transaction. Complaints come from fraud reports and, for 1% of honest
    transactions, from ordinary disputes. Point-in-time: only complaints filed
    in the 7 days before the transaction. Leaky: any complaint filed in the 7
    days after it, which is in the extract but not yet in the world."""
    rng = random.Random(seed)
    txns, _, _ = data.load()
    complaints = {}
    for x in txns:
        when = (x.reported_at if x.fraud
                else (x.t + rng.uniform(1, 168) if rng.random() < 0.01 else None))
        if when is not None:
            complaints.setdefault(x.sender, []).append(when)
    out = []
    for x in txns:
        times = complaints.get(x.sender, ())
        if leaky:
            out.append(float(any(x.t <= c <= x.t + 168 for c in times)))
        else:
            out.append(float(any(x.t - 168 <= c <= x.t for c in times)))
    return out
```

*Steps.*

1. Run `python -m labs.ch68_fraud_dataset.dataset_lab`.
2. Compare the three PR-AUCs in Part A; compare unreported frauds and PR-AUC for the three labellings in Part B.
3. Take the data later with a shorter maturity window: `--snapshot-day 40 --maturity-days 7`.

*Results to expect.* Table 68.2 gives the results (from the lab, default seed).

**Table 68.2.** Lab results: a leak and late labels

| Run | Result |
| --- | --- |
| Part A, point-in-time feature | PR-AUC 0.559 |
| Part A, leaky feature, offline report | PR-AUC 0.638 |
| Part A, leaky model in production | PR-AUC 0.431 |
| Part B, eventual labels | 243 frauds labelled; PR-AUC 0.561 |
| Part B, labels as known on day 30 | 195 labelled, 48 labelled honest; PR-AUC 0.535 |
| Part B, as known, last 14 days left out | 55,791 rows, 127 labelled, 0 hidden; PR-AUC 0.536 |
| `--snapshot-day 40 --maturity-days 7` | 39 hidden on day 40; 7-day window leaves 11 hidden |

The leak promised a jump from 0.559 to 0.638 and delivered a fall to 0.431. A fifth of the training frauds were labelled honest on the snapshot day; leaving out the immature fortnight removes all of them. PR-AUC hardly moves, from 0.535 to 0.536: about half the training rows go too, and on 103 test frauds a small gain could not be told from luck (Chapter 73).

*When your result differs.* The network and the reports use a fixed seed, so Table 68.2 must match exactly. If it differs, check that you left `--snapshot-day` and `--maturity-days` at their defaults; only the last row changes them.

*Limits of the lab.* The leaky feature is built on purpose and the report delays are generated, so real leaks are subtler and harder to find. The lab has no real extract jobs, no joins across systems and no clock skew.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say why the leaky model does worse than the honest one in production.
- [ ] I can say which frauds are most often unreported on day 30, and why.
- [ ] I can choose a maturity window from the report delays in Chapter 66.

### 68.8 Exercises and review questions: Recall the rules, count the unlabelled, extend the lab

The answers are under Chapter 68 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What makes a feature point-in-time?
2. Why is a field changed by the fraud itself the most dangerous leak?
3. What is label delay, and how is it handled?

*Apply*

4. On day 30 a snapshot labels 195 of the 243 training frauds that will eventually be known. How many are labelled honest, and what share of the training frauds is that?

*Extend the lab*

5. Leave out the last 7, 14 and 21 days. How do rows, frauds and PR-AUC change, and how long a maturity window would you choose?
6. Take the snapshot on day 45. How many frauds are unreported?
7. Compute "amount compared with usual" against the customer's median over the whole extract. How do offline and production results compare?

*Diagnose*

8. A team adds "amount compared with usual", using each customer's median over the whole extract, and sees the offline PR-AUC rise. In production the gain shrinks. Find the error.

*Interview question*

9. "How would you build a training set for a fraud model so that it matches what the model will see in production?"

*Write your own*

10. You want to predict something at your school or workplace, such as which pupils will not return next term. List five columns you could use and the day each value becomes known. Mark every leak, then set a snapshot day and a maturity window with a reason for each.

### 68.9 Design record: A decision record for the training set

With 48 of 243 frauds still labelled honest on day 30, Table 68.3 leaves the newest 14 days out of training. Measure your own report delay before you write that row in the Appendix A template.

**Table 68.3.** Decision record for the training set

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Feature timing | Compute every feature from events before its transaction | The leaky complaint feature reported PR-AUC 0.638 offline and gave 0.431 in production, against 0.559 point-in-time (from the lab) | A new feature is added |
| Whole-history aggregates | Use a median up to the transaction, not over the extract | The whole-extract median gave offline 0.527 and 0.521 on production's features, a milder leak (from the answer-key extensions) | The event history is rebuilt |
| Label cut | Label as known on the snapshot day and drop immature days | On day 30, 48 of 243 training frauds were labelled honest and PR-AUC fell to 0.535 (from the lab) | The report delay changes |
| Maturity window | 14 days | Leaving out 7, 14 and 21 days gives PR-AUC 0.475, 0.536 and 0.489 on 80,640, 55,791 and 31,244 rows (from the answer-key extensions) | Report delays are re-measured (Chapter 66) |
| Snapshot day | Record it with every dataset | On day 45, 40 of 346 frauds were unreported; a 14-day gap leaves none (from the answer-key extensions) | Retraining runs more often |

### 68.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Real extracts join dozens of tables owned by other teams, and each join is a place where today's value replaces the value at the time. Keep an append-only event log with an event time and a load time, and compute features from it as of each transaction. Chargebacks and complaints keep arriving for weeks, so the labels of any snapshot keep changing: store the snapshot date with the dataset so that a result can be reproduced. Fraud labels are also biased by what was checked: a transaction that was blocked never shows whether it was fraud.

*Review checklist.*

- Does every feature have an event time before its transaction?
- Is any field changed by the fraud itself, such as a complaint or a block?
- Are labels taken as of one stated snapshot day?
- Is the maturity window at least as long as the typical report delay?
- Is the offline metric compared with one measured on production's own features?
- Is the dataset stored with its snapshot day and code version?

*Failure stories.* In the lab, a complaint feature promised PR-AUC 0.638 offline and delivered 0.431 in production, worse than the 0.559 of the point-in-time feature (from the lab, default seed).

*Last checked.* December 2026. The authors, title, venue and year of the cited paper were checked; its text was not reread, so check any page before quoting it.

*Further reading.* Shachar Kaufman, Saharon Rosset and Claudia Perlich, "Leakage in Data Mining: Formulation, Detection, and Avoidance", KDD 2011. Chapter 66 measures the report delays and Chapter 72 builds the same features at serving time.

### 68.11 Summary: Compute features point-in-time, suspect fields the fraud changes and leave out immature labels

- Compute every feature from events before its transaction; keep an event history so you can.
- Suspect any field that changes because of the fraud.
- Label as of the snapshot, and leave out days whose labels have not matured.

Further reading: Shachar Kaufman, Saharon Rosset and Claudia Perlich, "Leakage in Data Mining: Formulation, Detection, and Avoidance", KDD 2011.

## Chapter 69: Validation

*Needs: Chapters 67 and 68. You will meet: walk-forward validation, group split. Time: about 1 hour to read, 1 hour for the lab.*

![A schoolgirl sits on a veranda bench reading an old question paper from a pile beside her. Through the wide doorway, a paper with a different pattern lies on the front desk of an exam room, and a teacher lays out more.](../figures/illustrations/out/69.svg)

**Opening picture.** She can answer every old paper. The paper waiting on the desk asks something new, so her practice marks promise too much.

### 69.1 The problem: Every estimate made from the past was about 0.2 too high

Before the fraud model goes live, the team must say how well it will work next month. The usual answer, split the data at random into training and test sets and report the test score, assumes next month looks like a random sample of last month. In fraud it does not: criminals change tactics, and the same victims and mule accounts appear on both sides of a random split.

On day 45 the gangs change their habits. How far can a score from the days before be trusted for the days after?

### 69.2 Learning goals: Estimate future performance and know what the estimate cannot see

By the end of this chapter you will be able to:

- split by time, by customer and at random, and say what each assumes;
- run walk-forward validation and read the spread of results;
- explain why no split predicts a change in fraud tactics;
- judge how much one window's score can move by chance;
- decide whether a shorter, recent training window helps.

### 69.3 Core ideas: Validate as you deploy, walk forward, hold out groups and know the limits

*Validate the way you deploy.* In production the model is trained on the past and used on the future. A validation that does the same (train before a date, test after it) measures that; a random split measures something easier.

**Walk-forward validation.** Repeating the train-then-test step at several dates: train on everything before each date, test on the following week. The series shows how stable the model is and when it starts to fail.

Figure 69.1 repeats the step six times, with days running across. In each row the first bar covers the training days and the second the test days. To the right stand the number of frauds in the test days and a bar for the PR-AUC (no unit, 0 to 1).

![Six rows on a scale of days 0 to 60. In each, a bar for the training days starts at day 0 and ends where the test days begin; each row trains on more days than the one above. Tested on days 21 to 27, PR-AUC is 0.296 on 54 frauds. Tested on days 28 to 34, PR-AUC is 0.632 on 61 frauds. Tested on days 35 to 41, PR-AUC is 0.461 on 42 frauds. Tested on days 42 to 48, PR-AUC is 0.495 on 70 frauds. Tested on days 49 to 55, PR-AUC is 0.281 on 75 frauds. Tested on days 56 to 59, PR-AUC is 0.186 on 20 frauds. A dashed line marks day 45, when the takeover gangs change their habits.](../figures/part7/figure_69_1.svg)

**Figure 69.1.** Test the way you will deploy: forward in time, again and again. The two weakest bars from day 49 on, hatched, come after the gangs changed; the last test period has only four days. Source: lab ch69_fraud_validation, `python -m labs.ch69_fraud_validation.validation_lab`, default seed.


**Group split.** A split that keeps every transaction of a customer or mule account on one side. If the same account appears in training and test, the model can score well by remembering it; holding out whole customers tests generalisation to new ones.

*Limits.* A test week has a few dozen frauds; its score moves by tenths with luck. And when tactics change, every estimate made from the past is optimistic; only monitoring (Chapter 75) sees the change.

*Takeaway.* Test the way you will deploy, forward in time and repeatedly, report the spread and hold out whole customers, then let monitoring catch what no split can.

### 69.4 Worked example: Three splits said 0.49 to 0.56 and the actual result was 0.312

Each way of estimating assumes something different, and Table 69.1 sets that beside what each said for days 45 to 59.

**Table 69.1.** Three estimates against the actual result

| Split of days 0 to 44 | Assumes | Estimate | Actual on days 45 to 59 |
| --- | --- | --- | --- |
| Random 70/30 | the future is a random sample of the past | 0.541 | 0.312 |
| By customer | new customers behave like old ones | 0.491 | 0.312 |
| By time (train 0 to 29, test 30 to 44) | next month is like this month | 0.561 | 0.312 |

All three were optimistic by about 0.2, because the fraud changed.

*Steps to check the table.*

1. Take the three estimates from Table 69.1: 0.541, 0.491 and 0.561.
2. Subtract the actual 0.312 from each: 0.229, 0.179 and 0.249.
3. All three gaps are between 0.18 and 0.25, so about 0.2, and the by-customer estimate is the least optimistic.

*Try it with.* Compute the gap for the by-time estimate if the actual had been 0.45. Would you still call it optimistic by about 0.2?

### 69.5 Trade-offs in practice: Window size, training history, gaps and precision

- *More windows or bigger windows.* More windows show stability; bigger ones hold more frauds and less noise. Choose bigger windows when the series jumps from week to week; choose more windows when you need to see when the model starts to fail.
- *Expanding or sliding training.* All history gives more examples; recent history follows change, if its labels have matured. Choose a sliding window when tactics change often; choose all history when fraud is stable and examples are scarce.
- *Gap or no gap.* Leaving out immature days (Chapter 68) avoids wrong labels and makes the test week further from training.
- *Precision of the estimate.* Report a range, not a point (Chapter 73).

### 69.6 Common mistakes: Four ways to trust a validation too much

- *Random splits for time-ordered data.* They mix the future into training.
- *One test window.* Its score is one draw.
- *Tuning on the test set.* Choose thresholds and settings on a validation window, then test once.
- *Treating the estimate as a promise.* Monitor after launch.

### 69.7 The lab: Three estimates and a walk forward

*Goal.* Estimate how a model trained on days 0 to 44 will do on days 45 to 59 with three splits and compare with the truth; then walk forward week by week.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch69_fraud_validation/validation_lab.py`. The takeover gangs change their habits from day 45 (Chapter 66). Each fit is the logistic regression from `labs/fraud/model.py`.

The three estimates and the truth:

```python
def estimates(seed=69):
    """Returns (random split, customer split, time split, truth) PR-AUC."""
    txns, _, rows = data.load()
    y = [int(x.fraud) for x in txns]
    known = [i for i, x in enumerate(txns) if x.day < 45]
    future = [i for i, x in enumerate(txns) if x.day >= 45]
    rng = random.Random(seed)
    shuffled = list(known)
    rng.shuffle(shuffled)
    cut = int(len(shuffled) * 0.7)
    random_est = fit_score(sorted(shuffled[:cut]), sorted(shuffled[cut:]), rows, y)
    senders = sorted({txns[i].sender for i in known})
    held = set(rng.sample(senders, k=len(senders) * 3 // 10))
    by_customer = fit_score([i for i in known if txns[i].sender not in held],
                            [i for i in known if txns[i].sender in held], rows, y)
    by_time = fit_score([i for i in known if txns[i].day < 30],
                        [i for i in known if txns[i].day >= 30], rows, y)
    truth = fit_score(known, future, rows, y)
    return random_est, by_customer, by_time, truth
```

*Steps.*

1. Run `python -m labs.ch69_fraud_validation.validation_lab`.
2. Compare the three estimates with the truth; read the walk-forward series.
3. Start later with longer windows: `--first-day 30 --window-days 10`.

*Results to expect.* Table 69.2 gives the results (from the lab, default seed).

**Table 69.2.** Lab results: three estimates and a walk forward

| Run | Result |
| --- | --- |
| Part A, random split | PR-AUC 0.541 |
| Part A, split by customer | 0.491 |
| Part A, split by time | 0.561 |
| Part A, actual on days 45 to 59 | 0.312 |
| Part B, test weeks from days 21 / 28 / 35 / 42 / 49 / 56 | 0.296 / 0.632 / 0.461 / 0.495 / 0.281 / 0.186 |
| `--first-day 30 --window-days 10` | days 30 to 39: 0.541; 40 to 49: 0.505; 50 to 59: 0.232 |

Every estimate from the past was about 0.2 too high; the walk forward shows both the noise from week to week and the fall after day 45.

*When your result differs.* The data and splits use fixed seeds, so Table 69.2 must match exactly. If it differs, check that `estimates` still uses `seed=69` and that you left `--first-day` and `--window-days` at their defaults for the first rows.

*Limits of the lab.* Each test week holds only a few dozen generated frauds, and one change of tactics on day 45 is built in. Training uses the labels as finally known, with no maturity gap, which flatters every score a little. Real fraud changes in more ways, at unknown dates, and the lab has no real customers.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say what each split assumes.
- [ ] I can say why the first test week scores low.
- [ ] I can say which of these numbers I would report, and how.

### 69.8 Exercises and review questions: Recall the splits, measure the gap, extend the lab

The answers are under Chapter 69 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Why should validation follow time for a fraud model?
2. What does walk-forward validation show that one split does not?
3. Why are all the estimates too high here?

*Apply*

4. A random split estimates a PR-AUC of 0.541 and the model scores 0.312 on the next fortnight. By how much was the estimate out, and as a share of the estimate?

*Extend the lab*

5. Repeat the random split with five different shuffles. How much does the estimate move?
6. Walk forward with 14-day windows from day 17.
7. For days 49 to 55, train on all earlier days, the last 21 days and the last 14 days. Does recency help?

*Diagnose*

8. A team reports the PR-AUC of its best test week, 0.632, as the score to expect next month. Find the error.

*Interview question*

9. "How would you validate a fraud model before launch, and what would you promise the business about its performance?"

*Write your own*

10. Take six weeks of one number you can count, such as loaves sold at the canteen. Forecast each of the last four weeks as the mean of all the weeks before it. Tabulate the four errors, give their mean and the worst, and say what you would promise the manager.

### 69.9 Design record: A decision record for the validation plan

The forward split forecast 0.561 and the model then scored 0.312, so Table 69.3 records a way of testing and promises no score. In your version (template in Appendix A), list the dates on which your own data changed.

**Table 69.3.** Decision record for the validation plan

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Split | Forward in time, with a maturity gap | The random, customer and time splits said 0.541, 0.491 and 0.561 against an actual 0.312 on days 45 to 59 (from the lab) | The data is not time-ordered |
| Repeats | Walk forward at several dates | Weekly PR-AUC ran 0.296, 0.632, 0.461, 0.495, 0.281 and 0.186 on 42 to 75 frauds in each full week and 20 in the last four days (from the lab) | Weekly fraud counts change a great deal |
| Spread | Report a range, not a point | Five random shuffles gave 0.513, 0.624, 0.537, 0.499 and 0.563 (from the answer-key extensions) | More frauds are labelled |
| Training window | All earlier days | For days 49 to 55 all earlier days gave 0.281, the last 21 days 0.287 and the last 14 days 0.288 (from the answer-key extensions) | Fresher labels or new features arrive |
| After launch | Compare live results with the walk-forward series | Every estimate from the past was about 0.2 too high after day 45 (from the lab); monitoring is Chapter 75 | The tactics of the gangs change |

### 69.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Validation should run as a script that anyone can repeat, with the cut-off dates, the gap and the seed written beside the result. Release approval usually needs one number, so agree early with risk staff which one it is and how wide its range is. Hold out customers as well as time if the model could memorise individuals, and keep one final test window untouched until the end. A validation score is a forecast made under old conditions: say so in the release note.

*Review checklist.*

- Does the split follow time, with a gap for immature labels?
- Is the result a series over several dates, not one window?
- Is a range reported, with the number of frauds in each window?
- Were thresholds and settings chosen on a validation window, not the test window?
- Could the same customer or account appear on both sides?
- Does the release note say what the estimate cannot see?

*Failure stories.* In the lab, every estimate made from days 0 to 44 said 0.49 to 0.56 and the model scored 0.312 once the takeover gangs changed their habits (from the lab, default seed).

*Last checked.* December 2026. Section 5.10 of the cited book was checked: it covers time series cross-validation.

*Further reading.* Rob J. Hyndman and George Athanasopoulos, *Forecasting: Principles and Practice*, 3rd edition, OTexts, 2021, section 5.10 (time series cross-validation). Chapter 68 sets the maturity gap and Chapter 73 puts intervals on a score.

### 69.11 Summary: Validate forward in time, report the spread and let monitoring see what no split can

- Validate forward in time, at several dates, with a maturity gap.
- Report the spread, not one number; hold out customers if memorising is possible.
- No validation sees a change in tactics; monitoring must.

Further reading: Rob J. Hyndman and George Athanasopoulos, *Forecasting: Principles and Practice*, 3rd edition, OTexts, 2021, section 5.10 (time series cross-validation).

## Chapter 70: Baselines, calibration and error analysis

*Needs: Chapters 67 to 69. You will meet: baseline scorer, calibrated score, Brier score, Platt scaling. Time: about 1 hour to read, 1 hour for the lab.*

![An older woman in a jacket leans over an office table and points at the first of three piles of cards. Behind the table a young analyst holds a single slip and looks at the piles, unsure.](../figures/illustrations/out/70.svg)

**Opening picture.** The analyst brings one score. The risk manager has three questions, and each pile of cards needs its own answer.

### 70.1 The problem: A score of 0.561 that answers none of the risk manager's questions

The fraud team now has a model with PR-AUC 0.561 on held-out days. The risk manager asks three questions the number does not answer. Is it better than the rules the analysts already run? When it says a transaction is 30% likely to be fraud, is that true? And which frauds does it miss, and which honest customers does it stop?

A baseline answers the first, a calibration check the second and an error analysis the third. Is the score better than the rules, can it be read as a probability, and whom does it miss?

### 70.2 Learning goals: Compare, calibrate and read the misses

By the end of this chapter you will be able to:

- compare a model with simple baselines at each one's own best threshold;
- check whether scores are probabilities with a reliability table, expected counts and the Brier score;
- recalibrate scores with Platt scaling fitted on later data;
- explain why calibration changes what scores mean but not how they rank;
- break results down by kind of fraud and kind of transaction, and read the misses one by one.

### 70.3 Core ideas: Baselines, calibration, Platt scaling and error analysis

**Baseline scorer.** A simple scorer that a model must beat to be worth its cost. The fairest baselines are the analysts' rules and the single strongest signal, each judged at its own cheapest threshold on the same held-out days. The comparison is then about ranking and not about one badly chosen cut-off.

**Calibrated score.** A score is calibrated when, of the transactions scored about p, a share p turn out to be fraud. Calibration matters whenever the number itself is used: an investigator queue sized by expected frauds, a threshold set from costs (Chapter 67), a loss reserve. Three checks: group scores into bands and compare each band's mean score with its fraud rate; compare the sum of all scores with the number of frauds; and compute the Brier score.

**Brier score.** The mean squared gap between each score and its outcome (1 for fraud, 0 for honest); the lower it is, the closer the scores are to the truth.

**Platt scaling.** Training with a weighted loss (Chapter 67) tells the model fraud is 50 times commoner than it is, so its scores are far too high. Platt scaling fits two numbers, a and b, so that sigmoid(a·z + b) matches outcomes on data the model did not train on, where z is the model's linear score. The function is increasing, so the order of transactions, and every ranking metric, stays the same.

Figure 70.1 shows the same model before and after Platt scaling. For each band of scores, one bar is the mean score and the other the share of transactions that was fraud, both from 0 to 1.

![Two bar charts side by side, one for the model with a weighted loss and one for the same model after Platt scaling. In each of three score bands one bar is the mean score and the bar beside it the share that turned out to be fraud. Weighted loss: for scores of 0.01 to 0.05 the mean score is 0.024 and the fraud rate 0.000; for scores of 0.05 to 0.2 the mean score is 0.117 and the fraud rate 0.042; for scores of 0.2 to 1 the mean score is 0.813 and the fraud rate 0.222; all scores add up to 180.1 expected frauds and 49 happened. After Platt scaling: for scores of 0.01 to 0.05 the mean score is 0.018 and the fraud rate 0.088; for scores of 0.05 to 0.2 the mean score is 0.087 and the fraud rate 0.088; for scores of 0.2 to 1 the mean score is 0.669 and the fraud rate 0.525; all scores add up to 46.7 expected frauds and 49 happened.](../figures/part7/figure_70_1.svg)

**Figure 70.1.** Before scaling, the model expects 180.1 frauds and 49 happen; after Platt scaling the total is close, at 46.7, but two of the three bands still miss. Scores of 0.01 to 0.05 are about five times too low even after scaling. Scores below 0.01 are left out of the bars. Source: lab ch70_fraud_baselines, `python -m labs.ch70_fraud_baselines.baseline_lab`, default seed.

*Error analysis.* Averages hide who the model fails. Slice results by fraud kind, channel and customer group, then read the misses and the false alarms individually: they show which feature is missing.

*Takeaway.* Beat a simple baseline, check that scores match fraud rates before using them as numbers, and read the misses by slice to find the missing feature.

### 70.4 Worked example: Before scaling the model expected nearly four times the frauds that happened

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

### 70.5 Trade-offs in practice: Scaling method, calibration data, rules and slice size

- *Platt or isotonic scaling.* Platt fits two numbers and needs little data; isotonic regression fits any increasing curve and needs many frauds to avoid overfitting. Choose Platt scaling when labelled frauds are few; choose isotonic when there are many.
- *Calibration data.* It must come after the training days and before the test days; using the test days to calibrate makes the check meaningless.
- *Rules beside the model.* A rule the model cannot learn yet (a new scam pattern) is worth keeping; a rule for a signal the model already uses only adds false alarms. Keep the rule when a new pattern has too few labels to learn; drop it when the model already scores that signal.
- *Slice size.* A slice with ten frauds cannot show a difference of a few points; report counts, not just percentages.

### 70.6 Common mistakes: Five ways to trust a score too soon

- *No baseline.* "PR-AUC 0.561" means nothing until the rules' figure sits beside it.
- *A baseline at a bad threshold.* Judge each scorer at its own best threshold.
- *Reading weighted scores as probabilities.* Recalibrate before anyone uses the number.
- *Ranking by rounded probabilities.* Very likely frauds round to exactly 1.0 and lose their order; rank by the linear score.
- *Only averages.* A model can be excellent on takeovers and poor on small scams.

### 70.7 The lab: Baselines, calibration and slices

*Goal.* Compare the model with two baselines, check and fix the calibration of a weighted model, and find whom the model fails.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch70_fraud_baselines/baseline_lab.py`. The models train on days 0 to 29 and are tested on days 30 to 44, as in Chapter 67. The rules flag a transaction within a day of a subscriber identity module (SIM) swap, from a new device, or to a new recipient for over three times the sender's usual amount.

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

*Limits of the lab.* The model is a small logistic regression on generated data and 49 frauds stand behind each calibration check. The scams are slightly too easy to catch (section 66.7): with the right phones, the best cost would be 259,600, not 234,800. The lab has no real investigators, no drifting fraud rate and no regulator.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say why the rules flag so many honest transactions.
- [ ] I can say why Platt scaling leaves PR-AUC unchanged.
- [ ] I can say what the misses have in common.

### 70.8 Exercises and review questions: Recall the checks, size the overstatement, extend the lab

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

### 70.9 Design record: A decision record for judging the model

The model beats the rules on cost in Table 70.3, 234,800 against 1,509,800. When you fill in the Appendix A template, use the rules your own team runs today as the baseline.

**Table 70.3.** Decision record for judging the model

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Baseline | Judge every scorer at its own cheapest threshold on the same held-out days | The rules cost 1,509,800 and the model 234,800 (from the lab) | The analysts change the rules |
| Calibration | Fit Platt scaling on days after training and before testing | The weighted model expected 180.1 frauds against 49; after scaling, 46.7 (from the lab) | The loss weights change |
| Rule beside the model | Do not add an always-flag rule after a SIM swap | The cost rises from 234,800 to 251,800 (from the answer-key extensions) | A scam pattern appears that the model cannot learn |
| Error analysis | Report counts by fraud kind and read every miss | The 6 misses were all scams to new recipients; no takeover was missed (from the lab) | A new kind of fraud appears |

### 70.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Rules and models run side by side for months, so keep the baseline's figures on the same held-out days each time the model is retrained. Calibration drifts when the fraud rate changes, so refit the scaling on recent matured labels and watch the expected count against the real one. Print the number of frauds beside every slice. Calibrated scores are also what an investigator queue and a loss reserve are sized from, so a miscalibrated model costs money before anyone looks at a ranking metric.

*Review checklist.*

- Is the model compared with the current rules at each one's own cheapest threshold?
- Is calibration fitted on days after training and before testing?
- Are expected and actual frauds compared, and the Brier score reported?
- Are results sliced by fraud kind and channel, with counts?
- Has someone read the misses and the false alarms one by one?
- Does the cost of any rule kept beside the model pay for its friction?

*Failure stories.* In the lab, the weighted model's scores added up to 180.1 expected frauds on days 38 to 44, when 49 happened (from the lab, default seed). Anyone sizing an investigator queue from them would have staffed for nearly four times the work.

*Further reading.* John C. Platt, "Probabilistic Outputs for Support Vector Machines and Comparisons to Regularized Likelihood Methods", in A. Smola, P. Bartlett, B. Schölkopf and D. Schuurmans (eds.), *Advances in Large Margin Classifiers*, MIT Press, 2000, pages 61 to 74. Alexandru Niculescu-Mizil and Rich Caruana, "Predicting Good Probabilities with Supervised Learning", ICML 2005. Chapter 67 sets the cost of a threshold and Chapter 71 turns these checks into promotion rules.

### 70.11 Summary: Beat a baseline, check calibration and read the misses

- Beat a baseline, each at its own best threshold, before claiming a model works.
- Check calibration with bands, expected counts and the Brier score; recalibrate on later data.
- Slice results and read the misses; they point to the next feature.

## Chapter 71: The training pipeline

*Needs: Chapters 67 to 70. You will meet: runs log, model registry, promotion check. Time: about 1 hour to read, 1 hour for the lab.*

![An investigator in a headscarf stands at the open doors of a tall cupboard filled with boxes of one shape and rests a hand on one of them, coloured orange. A man from the team stands on the other side with a hand to his head, unable to help.](../figures/illustrations/out/71.svg)

**Opening picture.** The boxes stand for models. One was running on the day of the fraud, but they all look alike and nobody wrote down which.

### 71.1 The problem: Nobody can say which model was running

Three months after launch, an investigator asks why the model let a fraud through, and the team cannot say which model was running. A notebook trained it on someone's laptop; the data has since been refreshed; retraining gives a different model. A training pipeline fixes this by making every model a recorded function of its inputs, and by letting a model into production only through a registry that checks it. What must be written down so that anyone can rebuild that model and show why it was allowed in?

### 71.2 Learning goals: Record, reproduce and promote with checks

By the end of this chapter you will be able to:

- list what a training run depends on and record a hash of each;
- show when two runs give the same model, and find what silently changes it;
- keep an append-only log of runs and their results;
- promote models through a registry with automatic checks, and roll back;
- explain why one run's score is not enough to promote a model.

### 71.3 Core ideas: Recorded inputs, a runs log, a registry and promotion checks

*A run is a function of its inputs.* The model depends on the config (loss, epochs, learning rate), the training data, the code, and the random seed. Fix all four and the weights come out the same, bit for bit; change any one and they may not. Record a hash of each, and a hash of the weights, so two runs can be compared at a glance.

*Data includes its order.* Stochastic gradient descent visits rows in a shuffled order that starts from the order it is given. A query without an ORDER BY can return the same rows in a different order and give a different model. Hash the rows in the order training sees them.

Figure 71.1 follows four runs from their hashed inputs to the registry, which two of them never reach.

![Data, code, and the config with its seed are each recorded by hash and feed one training run, which produces a model with a hash of its own. Every run adds a line to an append-only runs log. The model then goes through the promotion checks on calibration and PR-AUC. One that passes enters the model registry as the next version: version 1 is run 9 and version 2 is run 12. One that fails is not promoted, as with runs 10 and 11. Four of the log's lines read: run 9, PR-AUC 0.5579, expects 52.6 of 54 frauds; run 10, PR-AUC 0.4954, expects 245.6 of 54 frauds; run 11, PR-AUC 0.5637, expects 33.6 of 54 frauds; run 12, PR-AUC 0.5702, expects 46.5 of 54 frauds.](../figures/part7/figure_71_1.svg)

**Figure 71.1.** Every input is recorded, and only a model that passes the checks is promoted to the registry. The hashes shown are the first eight characters of those of run 9. Source: lab ch71_fraud_pipeline, `python -m labs.ch71_fraud_pipeline.pipeline_lab`, default seed.


**Runs log.** An append-only file in which every run adds one record: its inputs' hashes, its weights' hash and its validation results.

**Model registry.** The short list of runs allowed into production, each with a version number; promotion and rollback add to its history and never erase it.

**Promotion check.** An automatic test a challenger must pass before it enters the registry. A challenger must pass checks on matured labels (Chapter 68): calibration within a band, slices no worse (Chapter 70), and a ranking gain larger than chance. The last one is the hardest: one run's score includes luck from the seed.

*Takeaway.* Record the data, code, config and seed of every run, keep an append-only log and a registry, and promote a challenger only when it passes checks on more than one run.

### 71.4 Worked example: The seed alone moves PR-AUC by 0.06

Here is the same logistic regression on the same data in five runs, seed 0 twice and then seeds 1 to 3 (validation days 30 to 37, 54 frauds), in Table 71.1.

**Table 71.1.** PR-AUC and model hash by seed

| Seed | PR-AUC | Model hash |
| --- | --- | --- |
| 0 | 0.5579 | fc9e12800f6a |
| 0, again | 0.5579 | fc9e12800f6a |
| 1 | 0.4960 | 8f527eca8db4 |
| 2 | 0.5297 | c0b1d1748b1b |
| 3 | 0.5150 | 11cd23318443 |

The seed alone moves PR-AUC by 0.06, six times a 0.01 promotion margin. Any comparison of two single runs is partly a comparison of two seeds.

*Steps to check the table.*

1. The highest PR-AUC in Table 71.1 is 0.5579 (seed 0) and the lowest is 0.4960 (seed 1).
2. The spread is 0.5579 − 0.4960 = 0.0619, about 0.06.
3. Divide by the 0.01 margin: 0.0619 / 0.01 is about 6, so the seed alone can beat the margin six times over.

*Try it with.* Seed 3 gave 0.5150. By how much does seed 0 beat it, and would a 0.01 margin have promoted seed 0 over seed 3?

### 71.5 Trade-offs in practice: Exact or statistical, snapshot or query, automatic or human, strict or loose

- *Bit-for-bit or statistically reproducible.* Fixed seeds and single-threaded training give identical weights; parallel training on GPUs often cannot, so record the spread instead. Even the language version matters: Python 3.12 made sum() of floats more exact, so the same code trained different weights on 3.11 and on 3.13. The shared model code now adds floats in a plain loop, which gives the same weights on both. Record the environment with the run. Ask for bit-for-bit identity when it is cheap (one thread and a fixed seed); choose the recorded spread when training is parallel.
- *Snapshot or query.* Copying the training data costs storage; re-running a query is cheap but returns whatever the tables hold today.
- *Automatic or human promotion.* Checks catch the known failures; a person signs off the change that reaches customers. Add a person when a release touches customers directly; choose automatic promotion for low-risk retraining that passed every check.
- *Strict or loose margin.* A strict margin rejects real gains; a loose one promotes luck. Judge on several seeds or with a confidence interval (Chapter 73).

### 71.6 Common mistakes: Five ways to lose track of a model

- *Training from a notebook.* Nothing records what went in.
- *Unordered data.* The same rows in a new order make a new model.
- *Promoting on one run.* The winner may only have the luckier seed.
- *Validating on immature labels.* Recent frauds are not reported yet, so every model seems to expect too many frauds and the check says nothing about which model is good.
- *Overwriting the registry.* Without history there is nothing to roll back to.

### 71.7 The lab: A pipeline with a registry

*Goal.* Build a runs log and a registry; show what makes runs reproducible; promote and roll back models; rebuild a model from its record.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch71_fraud_pipeline/pipeline_lab.py`. Models train on days 0 to 29 and are validated on days 30 to 37, with the labels known by day 52. The runs log (`runs.jsonl`) and the registry (`registry.json`) go into a new temporary directory unless you pass `--runs-dir`.

One run, recorded:

```python
def run(config, runs_path, order="time"):
    """Train one model from `config` and append its record to the runs log."""
    d = snapshot(config["label_day"], order)
    params = {k: config[k] for k in ("loss", "epochs", "seed")}
    m = model.Logistic(**params).fit(d["train"]["X"], d["train"]["y"])
    y = d["test"]["y"]
    s, z = m.score(d["test"]["X"]), m.decision(d["test"]["X"])
    record = {
        "run": count_lines(runs_path) + 1,
        "config": config,
        "config_hash": sha(json.dumps(config, sort_keys=True)),
        "data_hash": data_hash(d["train"]["X"], d["train"]["y"]),
        "code_hash": sha(CODE.read_text()),
        "model_hash": sha(repr([round(w, 12) for w in m.w] + [round(m.b, 12)])),
        "pr_auc": round(model.pr_auc(y, z), 4),
        "expected": round(sum(s), 1),
        "actual": sum(y),
    }
    with open(runs_path, "a") as f:
        f.write(json.dumps(record, sort_keys=True) + "\n")
    return record
```

*Steps.*

1. Run `python -m labs.ch71_fraud_pipeline.pipeline_lab`.
2. Part A: compare the hashes and PR-AUC of runs with the same seed, other seeds, and the rows in another order.
3. Part B: read why each challenger is promoted or rejected.
4. Part C: compare the rebuilt champion's hashes with its record, then roll back.
5. Validate on immature labels with a stricter margin: `--margin 0.03 --label-day 38`.

*Results to expect.* Table 71.2 gives the results (from the lab, default seed).

**Table 71.2.** Lab results: a pipeline with a registry

| Run | Result |
| --- | --- |
| Part A, seed 0 twice | same data and model hashes; PR-AUC 0.5579 both times |
| Part A, seeds 1 to 5 | five different models; PR-AUC 0.4960 to 0.5337 |
| Part A, seed 0 with rows sorted by sender | different data hash and model; PR-AUC 0.5638 |
| Part B, run 9 (log loss, 3 epochs, seed 0) | expects 52.6 of 54; promoted as version 1 |
| Part B, run 10 (weighted loss) | expects 245.6; rejected |
| Part B, run 11 (6 epochs) | PR-AUC 0.5637 but expects 33.6; rejected |
| Part B, run 12 (seed 10) | PR-AUC 0.5702; promoted as version 2 |
| Part C | data, code and model hashes the same when rebuilt; rollback history 1, 2, 1; 13 runs logged |
| `--margin 0.03 --label-day 38` | 20 frauds labelled; every run rejected on calibration; the registry is empty |

Recording the inputs makes a model reproducible. The registry's checks stop the weighted model, but they also stop the 6-epoch model, which beats version 1 but happened to be badly calibrated with seed 0. They let in a challenger whose only change is its seed.

How far apart the seeds are shows in Figure 71.2, with one bar for each seed from 0 to 5; a bar's length is the PR-AUC, which has no unit.

![Six bars from zero give the PR-AUC of the same model, data and code under seeds 0 to 5: 0.5579, 0.4960, 0.5297, 0.5150, 0.5337, 0.4987. Seed 0 is marked. The highest and the lowest are 0.06 apart.](../figures/part7/figure_71_2.svg)

**Figure 71.2.** Seed 0 gives PR-AUC 0.5579 and seeds 1 to 5 give 0.4960 to 0.5337, so one seed is one draw. Nothing but the seed changed between the bars. Source: lab ch71_fraud_pipeline, `python -m labs.ch71_fraud_pipeline.pipeline_lab`, default seed.

*When your result differs.* The seeds, data order and registry rules are fixed, so Table 71.2 must match exactly. If the hashes differ, check that the rows are in the default order and that the shared model code adds floats in a plain loop; if only the last row differs, check `--margin` and `--label-day`.

*Limits of the lab.* The registry is a file on one machine, the model is a small logistic regression and only 54 frauds stand behind each check. The lab has no scheduler, no model server and no person signing off a release.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can name the four things a run depends on.
- [ ] I can say why sorting the rows changed the model.
- [ ] I can say why version 2 should not have been promoted.

### 71.8 Exercises and review questions: Recall the record, measure the spread, extend the lab

The answers are under Chapter 71 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What must be recorded to rebuild a model exactly?
2. Why keep an append-only log of runs and their results, and a registry with history, rather than a single "current model" file?
3. Why is one run's validation score not enough to promote a model?

*Apply*

4. Seeds 0 to 3 gave PR-AUC 0.5579, 0.4960, 0.5297 and 0.5150. How wide is the spread, and how many times the 0.01 promotion margin is it?

*Extend the lab*

5. Train seeds 0 to 19. How wide is the spread, and how many seeds beat seed 0 by the margin?
6. Compare 3 and 6 epochs on the mean of seeds 0 to 4. Which is better, and does its calibration pass?
7. Change the label day in the config to 44 and to 40. Which changes the training data, according to the data hash?

*Diagnose*

8. A team promotes a challenger because one run of it scores 0.01 higher PR-AUC than the champion's one run. Find the error.

*Interview question*

9. "Design the training and release process for a fraud model so that any model in production can be explained, rebuilt and rolled back."

*Write your own*

10. Choose a report your workplace or school makes every month, such as the stock value. List every input a colleague needs to rebuild last month's figure exactly. Then write a rule, with a number, that a new version must pass before it replaces the old one, and the step back.

### 71.9 Design record: A decision record for the release process

A promotion margin of 0.01 looks strict until the seeds are run: the same model scores anywhere from 0.4960 to 0.5712. Table 71.3 therefore asks for several seeds. Measure the spread of your own model first, then set the margin in your copy of the Appendix A template.

**Table 71.3.** Decision record for the release process

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Recorded inputs | Hash the config, the data in order, the code and the seed; log every run append-only | Sorting the rows changed the data hash and moved PR-AUC from 0.5579 to 0.5638 (from the lab) | A new input, such as the environment, can change a model |
| Promotion margin | 0.01, judged on several seeds and not on one run | Seeds 0 to 19 span PR-AUC 0.4960 to 0.5712, and 2 of the 19 other seeds beat seed 0 by the margin (from the answer-key extensions) | The spread of seeds is re-measured |
| Calibration check | Expected frauds within reach of those labelled, on matured labels | The weighted run expected 245.6 of 54 and was rejected; with labels known by day 38 only 20 frauds were labelled and all four runs were rejected (from the lab) | Labels mature faster or slower (Chapter 68) |
| Registry | Append-only history; rollback moves the current pointer | After a rollback the history reads 1, 2, 1, with 13 runs logged (from the lab) | Promotion needs a human sign-off |

### 71.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Real pipelines add a feature store, a scheduler and a model server, and each is another input to record. Parallel training on several processors or GPUs often cannot give identical weights, so record the spread of several runs and judge a challenger against it. Keep the environment with the run (section 71.5). A person should still sign off the release that reaches customers.

*Review checklist.*

- Does every run record the config, the data in the order training sees it, the code and the seed?
- Is the runs log append-only?
- Can the champion be rebuilt from its record, with the same hashes?
- Is a challenger judged on several seeds or with an interval, not on one run?
- Are the checks run on matured labels?
- Can the previous version be redeployed in one step?

*Last checked.* December 2026. The language-version note (Python 3.11 and 3.13 float sums) was checked against the lab, not a vendor page; recheck it on your own versions. The authors, titles, venues and years of the cited papers were checked.

*Failure stories.* In the lab, version 2 was promoted although the only change from version 1 was the seed. A better 6-epoch model was rejected because seed 0 happened to expect only 33.6 of 54 frauds (from the lab, default seed).

*Further reading.* D. Sculley and others, "Hidden Technical Debt in Machine Learning Systems", NIPS 2015, pages 2503 to 2511. Eric Breck, Shanqing Cai, Eric Nielsen, Michael Salib and D. Sculley, "The ML Test Score: A Rubric for ML Production Readiness and Technical Debt Reduction", IEEE Big Data 2017. Chapter 73 gives the confidence intervals that the promotion margin needs.

### 71.11 Summary: Record every input, promote through checks and judge on more than one run

- Record a hash of the config, data (in order), code and seed for every run, and log runs append-only.
- Promote through a registry with checks on matured labels, and keep the history for rollback.
- Judge challengers on several seeds or with confidence intervals; one run is partly luck.

## Chapter 72: Features and training-serving skew

*Needs: Chapters 66 to 71. You will meet: training-serving skew, feature registry. Time: about 1 hour to read, 1 hour for the lab.*

![Two kitchens stand side by side with a wall between them, and the same recipe sheet hangs in both. A man measures salt with a big spoon; a woman in the other kitchen measures it with a tiny one.](../figures/illustrations/out/72.svg)

**Opening picture.** Same recipe, two spoons, and no alarm sounds. The kitchens stand for two programs that work out the same number in two different ways.

### 72.1 The problem: A model can be wrong in production while nothing crashes

The model was trained on features computed in batch from history. In production, a separate service computes the same features one transaction at a time, written by another team from a description in a ticket. If the two disagree, the model receives inputs it never saw in training, and nothing crashes: the scores are simply wrong. How do you know the service computes each feature the way training did, and what does a mismatch cost?

### 72.2 Learning goals: Find skew, price it and refuse to serve a mismatch

By the end of this chapter you will be able to:

- describe a feature by its definition, window, owner and version in a registry;
- find training-serving skew by comparing served values with a batch recomputation;
- measure what a skew costs when the threshold was chosen on clean features;
- explain why a skew that touches few transactions can cost the most;
- refuse to serve a model whose feature versions do not match.

### 72.3 Core ideas: Feature definitions, skew, why ranking metrics miss it and one checked definition

*A feature is a definition, not a column.* "Sender's transactions in the last 24 hours" fixes the window, the clock and what counts. "Transactions today" is a different feature with the same column name.

**Feature registry.** The record of each feature's definition, window, version and owner; the model records which versions it was trained on.

**Training-serving skew.** Any difference between the values a model learned from and the values it is served. Common causes: two code paths (batch SQL and online code), different windows, a different statistic (mean for median), time zones, defaults for missing values, and stale copies of reference data.

Figure 72.1 counts the same payments twice and gets 4 in training and 1 in serving.

![An example. Past payments go from the history store through the training code, which counts the sender's transactions in the last 24 hours and gets 4. A live payment goes from a phone through the serving code, which counts since midnight and gets 1. A time line between them shows the same 4 earlier transactions and the two windows. The two values do not match: that is a training-serving skew.](../figures/part7/figure_72_1.svg)

**Figure 72.1.** Training and serving must compute each feature from the same definition, or the model sees different inputs. Here the same four payments count as 4 in training and 1 in serving. The payments on the time line are an example. Source: section 72.3.


*Why ranking metrics miss it.* Skew often shifts many scores a little in the same direction, which barely changes their order, so PR-AUC hardly moves. But the threshold was chosen on clean scores, so the number of alerts and the frauds caught change. And a skew can land exactly on the transactions that matter: new accounts, night transfers, first payments.

*One definition, checked.* The cure is to compute each feature with one piece of code for both training (replayed point in time) and serving, or to log served features and train on the logs. The guard is a skew check: recompute a sample of served features offline and alert on any mismatch.

*Takeaway.* Define each feature once, compare a sample of served values with the offline ones, and judge skew by what it costs at the threshold, since PR-AUC will hardly show it.

### 72.4 Worked example: The stale copy touches 1.5% of transactions and costs four times as much as no skew

Four plausible mistakes in the serving code, on days 30 to 44, with the model trained and the threshold chosen on clean features (no skew: 97 frauds caught, cost 234,800), in Table 72.1:

**Table 72.1.** Four serving mistakes and their cost

| Mistake | Transactions whose feature differs | Frauds caught | Cost at threshold 0.030 |
| --- | --- | --- | --- |
| Mean instead of median of past amounts | 99.7% | 92 | 398,900 |
| Count since midnight instead of 24 hours | 44.2% | 95 | 280,300 |
| Hour read in UTC instead of East Africa Time | 8.9% | 98 | 219,400 |
| Account ages from a copy of the sign-up table taken at launch | 1.5% | 88 | 985,300 |

The stale copy changes only 838 transactions, but 11 of the 103 frauds are among them: fraud is nearly seven times as common there as overall. It costs four times as much as no skew.

*Steps to check the table.*

1. Take the stale copy's cost from Table 72.1, 985,300, and the cost with no skew, 234,800.
2. Subtract: 985,300 − 234,800 = 750,500 more.
3. Divide: 985,300 / 234,800 is about 4.2, so four times as much.

*Try it with.* The UTC mistake costs 219,400. How much less than no skew is that, and why should it not be kept?

### 72.5 Trade-offs in practice: Shared code or logs, exact or approximate, fresh or cached, sample size

- *Shared code or logged features.* Shared code keeps definitions identical but ties batch and online systems to one language. Logging the served features is exact, but the history begins only on the day logging starts. Choose shared code when both systems can run one language; choose logging when they cannot, and accept the wait for history.
- *Exact or approximate features.* Online systems may approximate (a sketch for distinct counts); then train on the same approximation. Choose approximate counts, and train on them, when exact counts are too slow online; choose exact when the data is small enough.
- *Freshness of reference data.* A copy is fast and cheap; a live lookup is fresh but adds latency (Chapter 74).
- *Check size and tolerance.* A larger sample finds rare mismatches; deterministic features should have zero tolerance.

### 72.6 Common mistakes: Five ways to let two implementations drift apart

- *Two implementations from one description.* They will differ somewhere.
- *Judging skew by PR-AUC.* Check the feature values and the alert counts.
- *A tolerance for deterministic features.* Any mismatch is a bug.
- *Silent defaults.* A missing value replaced by a typical one hides the very cases that are new.
- *Changing a definition in place.* Give it a new version and retrain.

### 72.7 The lab: A serving service with four mistakes

*Goal.* Compute features again in a serving service, introduce four mistakes, measure what each costs, and catch them with a skew check and a feature registry.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch72_fraud_features/feature_lab.py`. Batch features come from `labs/fraud/data.py`; the serving service keeps its own state in memory and sees one transaction at a time. The model trains on days 0 to 29 and its threshold is chosen on days 30 to 44 with clean features. For simplicity these are the same days that the lab measures, so the cost without a skew looks slightly better than it would in practice. A real team chooses the threshold on earlier days.

The serving code, with the switches for the four mistakes:

```python
    def features(self, x):
        past = self.amounts[x.sender]
        if not past:
            usual = x.amount
        elif "mean" in self.skews:
            usual = sum(past) / len(past)
        else:
            usual = sorted(past)[len(past) // 2]
        st = self.times[x.sender]
        while st and st[0] < x.t - 24:
            st.popleft()
        if "day" in self.skews:
            midnight = math.floor(x.t / 24) * 24
            count = sum(1 for t in st if t >= midnight)
        else:
            count = len(st)
        ...
            signup = self.meta["signup"].get(x.recipient, -900)
            if "stale" in self.skews and signup > 30:
                signup = -900                     # not in the launch-day copy: the default
            age = x.t / 24 - signup
        ...
        hour = int((x.t - 3) % 24) if "utc" in self.skews else int(x.t % 24)
```

*Steps.*

1. Run `python -m labs.ch72_fraud_features.feature_lab`.
2. Part A: check that the serving code with no skew matches the batch features, then read how often each feature differs with the mistakes on.
3. Part B: compare PR-AUC, frauds caught and cost for each mistake at the launch threshold.
4. Part C: read the skew check's alerts and the registry's decisions.
5. Check only the stale copy with a looser tolerance: `--skews stale --tolerance 0.02`.

*Results to expect.* Table 72.2 gives the results (from the lab, default seed).

**Table 72.2.** Lab results: a serving service with four mistakes

| Run | Result |
| --- | --- |
| Part A, no skew | 0 features differ |
| Part A, all four mistakes | amount against usual 99.7%; sender's 24-hour count 44.2%; night 8.9%; recipient's account age 1.5% |
| Part B, no skew | PR-AUC 0.561; 97 caught, 280 honest flagged; cost 234,800 |
| Part B, since midnight / mean / UTC | costs 280,300 / 398,900 / 219,400; PR-AUC 0.569 / 0.568 / 0.547 |
| Part B, stale copy | PR-AUC 0.527; 88 caught, 225 honest flagged; cost 985,300 |
| Part B, all four | PR-AUC 0.524; 84 caught, 190 honest flagged; cost 1,141,000 |
| Part C, 574 sampled transactions, tolerance 1% | alerts on all four: amount against usual 100.0%; sender's 24-hour count 45.1%; recipient's account age 1.6%; night 8.9% |
| Part C, registry | deploys with matching versions; refused after sender\_24h becomes version 2 |
| `--skews stale --tolerance 0.02` | no alert: the costliest mistake passes the check |

Skew barely moves PR-AUC, but it changes what the launch threshold catches, and the rarest mismatch costs most. The UTC mistake happens to lower the cost slightly; a mistake can help by luck and still be a mistake.

*When your result differs.* The data and model use fixed seeds, so Table 72.2 must match exactly. If it differs, check that `labs/fraud/data.py` is unchanged; if only the last row differs, check that you passed `--skews stale --tolerance 0.02` and left the other options at their defaults.

*Limits of the lab.* The serving service is a few lines of Python with four planted mistakes, and 103 frauds stand behind each cost. Real services have more features, more teams and mistakes nobody has listed yet.

Two mistakes stand out from the rest in Figure 72.2 only when they are priced: each bar is the total cost on days 30 to 44, in shillings.

![Six bars from zero give the total cost of the same model and threshold under each serving mistake: no skew 234,800, night hours read in UTC 219,400, count since midnight 280,300, mean, not median, amount 398,900, stale copy of account ages 985,300, all four together 1,141,000 shillings. A dashed line marks the cost with no skew. The stale copy and all four together are marked as the costliest.](../figures/part7/figure_72_2.svg)

**Figure 72.2.** No skew costs 234,800; the stale copy costs 985,300 and all four together 1,141,000. Compare each bar with the dashed line, which marks the cost with no skew. Source: lab ch72_fraud_features, `python -m labs.ch72_fraud_features.feature_lab`, default seed.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say why PR-AUC rose with two of the mistakes while the cost rose too.
- [ ] I can say why the stale copy hurts scams more than takeovers.
- [ ] I can say what tolerance a skew check should use for these features.

### 72.8 Exercises and review questions: Recall the skew, price a mistake, extend the lab

The answers are under Chapter 72 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is training-serving skew, and what causes it?
2. What does a feature registry record, and how does it prevent skew?
3. Why can a skew raise costs while PR-AUC stays the same?

*Apply*

4. In Table 72.1 the stale copy costs 985,300 and no skew costs 234,800. How much more is that, and how many times as much?

*Extend the lab*

5. Count frauds caught by kind with correct and with stale account ages. How many transactions does the stale copy change, and how many frauds are among them?
6. Run the skew check on the stale copy with tolerance 0, sampling every 50th, 200th and 1,000th transaction. When is it caught?
7. Train and serve the model on the mean instead of the median. Is the mean a worse feature?

*Diagnose*

8. A team compares PR-AUC on training and on serving data, finds no change and concludes there is no training-serving skew. Find the error.

*Interview question*

9. "Your fraud model performed well offline and badly in production, with no errors in the logs. How do you find out whether training-serving skew is the cause, and how do you prevent it?"

*Write your own*

10. Find a number that two people at a clinic, shop or school work out separately, such as waiting time. Write both definitions and apply them to the same ten cases. Give the share that differ and one decision that changes, then write a single definition with a version number.

### 72.9 Design record: A decision record for feature serving

A stale copy that cost 985,300 passed a check with a 2% tolerance, which is why Table 72.3 allows none. In your own record (template in Appendix A), name every reference table you copy and how old each copy may get.

**Table 72.3.** Decision record for feature serving

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Feature definition | One definition per feature, with a name, version, owner and window, computed by the same code for training and serving | The mean in place of the median differed on 99.7% of transactions and raised the cost from 234,800 to 398,900 (from the lab) | A feature can only be approximated online, so training must use the same approximation |
| Skew check | Recompute a sample of served features offline; zero tolerance for deterministic features | A 2% tolerance passed the stale copy that cost 985,300; checking every 1,000th transaction found nothing (from the lab and the answer-key extensions) | A feature is statistical and cannot match exactly |
| Reference data | Refresh the copy often, or look it up live and pay the latency (Chapter 74) | The stale copy changed 838 transactions, and 11 of the 103 frauds were among them (from the lab) | The latency budget cannot afford a live lookup |
| Version pin | The model records its feature versions and is refused when they differ | The registry deployed the model with matching versions and refused it after sender\_24h became version 2 (from the lab) | A definition must change: give it a new version and retrain |

### 72.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Real systems add a feature store, streaming jobs that compute counts as events arrive, and a backfill job that rebuilds history when a definition changes. Each is one more place where the training and serving values can part. Log the features a model was served, with their versions, so that a doubtful score can be recomputed later. Watch the distribution of each served feature against its training distribution as a second line of defence, for features that cannot be matched exactly.

*Review checklist.*

- Does every feature have one definition, a version and an owner in a registry?
- Is each feature computed by the same code for training and for serving, or are served values logged and used for training?
- Does a skew check recompute a sample of served features offline, with zero tolerance for deterministic ones?
- Is the sample large enough to contain the rare cases, such as new accounts?
- Does the model record its feature versions, and does the service refuse a mismatch?
- Is reference data refreshed, or looked up, often enough?

*Failure stories.* In the lab, a copy of the sign-up table taken at launch changed only 1.5% of transactions, yet it cost 985,300 against 234,800 with no skew (from the lab, default seed). The newest accounts are where mule activity concentrates. A 2% tolerance on the skew check let it through.

*Further reading.* Martin Zinkevich, "Rules of Machine Learning: Best Practices for ML Engineering", Google, rules 29 to 37 (training-serving skew). Eric Breck and others, "The ML Test Score" (Chapter 71), the tests on data and features.

*Last checked.* December 2026. Rules 29 to 37 of the Google guide were checked: they are its section on training-serving skew. For the ML Test Score paper, the authors, title and year were checked.

### 72.11 Summary: Define each feature once, check what is served and judge skew by cost

- Give each feature one definition, a version and an owner, and compute it with the same code for training and serving.
- Check served features against a batch recomputation, with zero tolerance for deterministic features.
- Judge skew by feature values and alert counts, not by PR-AUC.

## Chapter 73: Measuring with uncertainty

*Needs: Chapters 67, 69 and 71. You will meet: bootstrap interval, paired comparison, statistical power, A/A test. Time: about 1 hour to read, 1 hour for the lab.*

![At an open-air market an old trader on a stool tosses a coin and watches it in the air. Two almost equal heaps of beans lie on a mat in front of him. A shopper with a basket watches the coin too.](../figures/illustrations/out/73.svg)

**Opening picture.** The piles stand for the scores of two models. One looks slightly bigger, but with so small a gap, a coin would choose equally well.

### 73.1 The problem: A gain of 0.008 in PR-AUC may be luck, and a two-week test may see nothing

The team wants to replace the 3-epoch model with a 6-epoch one: its PR-AUC is 0.569 against 0.561. Then the product manager proposes an online test: half the customers on each model for two weeks. Both plans assume that the numbers mean more than they do. A test set with 103 frauds, and an experiment that sees seven frauds a day, carry a lot of luck. How much of a metric's movement is luck, and how long must a test run to see a real change?

### 73.2 Learning goals: Put an interval on a metric, size a test and catch peeking

By the end of this chapter you will be able to:

- put a bootstrap confidence interval on a metric, and on the difference between two models;
- say whether a test set can separate two models;
- compute how many frauds, and so how many days, an online test needs;
- run an A/A test and use the share it calls significant to check the set-up;
- explain why daily peeking at an experiment invents winners;
- compare a model's errors between two customer groups, with counts and intervals.

### 73.3 Core ideas: Bootstrap intervals, paired comparison, power and A/A tests

**Bootstrap interval.** Draw a new test set of the same size from the old one, with replacement; recompute the metric; repeat a few hundred times. The middle 95% of the values is a confidence interval. It shows roughly how much the metric would move on another test set from the same period.

Figure 73.1 draws the steps and the intervals for two models, each on its own. PR-AUC (no unit) runs across, and a bar's height is how many of the 200 resamples gave that value.

![The test set of 54,246 transactions is redrawn 200 times, with replacement, and PR-AUC is worked out on each new set. Below, two histograms of the 200 values, where a bar's height is how many values fell there. For 3 epochs the PR-AUC is 0.561 and the middle 95% runs from 0.468 to 0.644. For 6 epochs the PR-AUC is 0.569 and the middle 95% runs from 0.473 to 0.646. The two intervals overlap almost completely.](../figures/part7/figure_73_1.svg)

**Figure 73.1.** Resampling the transactions 200 times gives a spread of PR-AUC values, whose middle 95% is the interval. The dashed lines mark the PR-AUC of the test set itself. Source: lab ch73_fraud_measurement, `python -m labs.ch73_fraud_measurement.measure_lab`, default seed.

**Paired comparison.** Scoring two models on the same resample, so that they share the luck of the test set. The interval on the difference is then much narrower than the two separate intervals suggest.

**Statistical power.** The chance that a test detects an effect of a stated size when it is real. For fraud, the sample size is the number of frauds, not transactions. Detecting a catch rate of 90% against 85% needs about 680 frauds in each arm, if false alarms are held to 5% and the chance of detection is to be 80%. At seven frauds a day, that is months, not weeks.

**A/A test.** An experiment that gives both arms the same model, so that any "significant" difference is a false alarm; about 5% of such tests should show one.

*Peeking.* Checking every day and stopping at the first p below 0.05 gives the noise thirty chances to cross the line. Here p is the chance of a difference at least this large when the two arms are really the same.

*Takeaway.* Put an interval on every metric, compare models on the same resample, size tests by the number of frauds, and plan the looks so that peeking cannot invent a winner.

### 73.4 Worked example: The 6-epoch gain of 0.007 sits inside an interval that includes zero

The 3-epoch and 6-epoch models on days 30 to 44 (103 frauds), 200 bootstrap resamples, in Table 73.1:

**Table 73.1.** PR-AUC with 95% intervals for 3 and 6 epochs

|  | PR-AUC | 95% interval |
| --- | --- | --- |
| 3 epochs | 0.561 | 0.468 to 0.644 |
| 6 epochs | 0.569 | 0.473 to 0.646 |
| 6 minus 3, paired | +0.007 | -0.047 to +0.053 |

The difference is less than a twentieth of the width of either interval, and its own interval includes zero. The 6-epoch model is ahead on 65% of resamples: a little better than a coin.

*Steps to check the table.*

1. The 3-epoch interval is 0.644 − 0.468 = 0.176 wide.
2. The paired difference is +0.007, taken before rounding; the rounded scores, 0.569 − 0.561, would give 0.008.
3. Divide: 0.007 / 0.176 is about 0.04, under a twentieth (0.05) of the width.

*Try it with.* How wide is the paired interval, from -0.047 to +0.053? Is it narrower than 0.176, and does it include zero?

### 73.5 Trade-offs in practice: Offline or online, which metric, fixed or sequential, which unit

- *Offline or online.* Offline comparisons on long held-out periods use every fraud at once; online tests measure real effects (customer behaviour, latency) but see frauds slowly. Compare offline when the question is about ranking quality; choose online when the effect depends on customer behaviour or latency.
- *Metric choice.* Catch rate needs frauds; the false-alarm rate uses every honest transaction and reaches significance much faster, which makes it a good guardrail.
- *Fixed horizon or sequential.* A fixed horizon is simple; a sequential design allows early stopping with a stricter bar at each look. Choose a fixed horizon when nobody will look early; choose sequential when a bad model must be stopped quickly.
- *Unit of randomisation.* Splitting by customer avoids one customer seeing both models; then analyse by customer.

### 73.6 Common mistakes: Five ways to read noise as a result

- *Single numbers.* Report the interval, and for comparisons the paired interval.
- *Underpowered tests.* A two-week test of a small fraud improvement is mostly noise; work out the duration first.
- *Peeking.* Stopping at the first good-looking day multiplies false winners.
- *Counting transactions as independent* when customers were randomised.
- *No A/A test.* It is the cheapest check that the experiment machinery is honest.

### 73.7 The lab: Intervals, power and A/A tests

*Goal.* Put intervals on two models' PR-AUC and on their difference; work out how long an online test must run; run A/A tests with and without daily peeking; and compare false alarms between customer groups.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch73_fraud_measurement/measure_lab.py`. Part A uses the 3- and 6-epoch models (seed 0) on days 30 to 44. Part B assumes a catch rate of 85% for the current model. Part C trains on days 0 to 29, splits customers into two arms by a salted hash and compares the share of honest transactions flagged on days 30 to 59. Part D counts the 3-epoch model's errors by customer group at the threshold 0.030.

The paired bootstrap; each resample is a list of counts, so it needs one pass instead of a sort:

```python
def bootstrap(y, a, b=None, resamples=200, seed=73):
    """Resample transactions with replacement (as counts, so each resample
    costs one pass, not a sort). Returns the sorted PR-AUCs of `a`, or of
    a - b when `b` is given (both scored on the same resample)."""
    rng = random.Random(seed)
    n = len(y)
    oa = sorted(range(n), key=lambda i: -a[i])
    ob = sorted(range(n), key=lambda i: -b[i]) if b is not None else None
    out = []
    for _ in range(resamples):
        w = [0] * n
        for _ in range(n):
            w[rng.randrange(n)] += 1
        va = weighted_pr_auc(oa, y, w)
        out.append(va - weighted_pr_auc(ob, y, w) if b is not None else va)
    return sorted(out)
```

*Steps.*

1. Run `python -m labs.ch73_fraud_measurement.measure_lab`.
2. Part A: compare the two intervals with the paired interval on the difference.
3. Part B: read how many frauds and days the online test needs, and its power after 14, 30 and 90 days.
4. Part C: compare the share of A/A tests called significant once at the end and with daily peeking.
5. Part D: compare the false-alarm rates of busy, quiet and new customers, and the width of each interval.
6. Look for a bigger improvement with fewer A/A tests and resamples: `--lift 0.1 --salts 50 --resamples 100`.

*Results to expect.* Table 73.2 gives the results (from the lab, default seed).

**Table 73.2.** Lab results: intervals, power, A/A tests and customer groups

| Run | Result |
| --- | --- |
| Part A, 3 epochs | PR-AUC 0.561, interval 0.468 to 0.644 |
| Part A, 6 epochs | PR-AUC 0.569, interval 0.473 to 0.646 |
| Part A, 6 minus 3, paired | +0.007, interval -0.047 to +0.053; 6 epochs ahead in 65% of resamples |
| Part B, 85% against 90% | 683 frauds per arm, about 199 days; power 13% / 20% / 47% after 14 / 30 / 90 days |
| Part C, tested once after 30 days | 8.0% of 200 A/A tests significant |
| Part C, tested daily | 31.5% significant |
| Part D, honest transactions flagged | busy 233 of 46,794; quiet 32 of 5,007; new 20 of 2,294 |
| `--lift 0.1 --salts 50 --resamples 100` | 138 frauds per arm, about 41 days; power 40% / 68% / 99%; A/A 6.0% once, 38.0% with daily peeking |

The two models cannot be told apart on this test set. A two-week online test would detect a five-point improvement in catch rate only 13% of the time, and daily peeking turns 5% false alarms into about a third.

*One threshold, two groups.* An average can hide a group that is treated worse. A real team might compare rural agents with town agents. The lab has no districts, so Part D compares busy customers with quiet ones, who made fewer than 20 transactions on days 0 to 29:

```text
Part D: errors by customer group on days 30-44 (3 epochs, threshold 0.030)
  busy   2335 customers: 233 of 46,794 honest flagged, 0.50% (0.43% to 0.57%); caught 82 of 87
  quiet   660 customers:  32 of  5,007 honest flagged, 0.64% (0.42% to 0.90%); caught 15 of 16
  new     160 customers:  20 of  2,294 honest flagged, 0.87% (0.50% to 1.30%); caught 0 of 0
  quiet minus busy, false alarms: -0.08 to +0.41 percentage points
```

The interval on the gap includes zero, so these days do not show that quiet customers are treated worse, nor that they are treated equally.

The **base rate**, each group's own share of fraud, differs too: 0.32% for quiet customers and 0.19% for busy ones. Both groups have about 94% of their frauds caught, so in these counts an alarm on a quiet customer is right more often: 15 of 47, against 82 of 315. With only 47 alarms, that gap too could be luck. When base rates differ, an imperfect model cannot in general give both groups the same false-alarm rate, catch rate and precision. The team must say which error matters most; here it is the false alarm, which delays an honest customer.

New customers, who joined after day 0, are counted apart. Only 160 are new, so their interval is over five times as wide, and with no frauds they have no catch rate. They also have the highest false-alarm rate: their gap to busy customers runs from about 0.0 to +0.8 percentage points, so look at them first. The team's next step is to collect more days, read the false alarms on new and quiet customers and print these lines for every release.

*When your result differs.* The bootstrap uses `seed=73` and the models use seed 0, so Table 73.2 must match exactly. If it differs, check that `resamples` is still 200 and that you left `--lift`, `--salts`, `--quiet` and `--resamples` at their defaults; only the last row changes them. Part D always uses 1,000 resamples.

*Limits of the lab.* Only 103 generated frauds stand behind each interval, and the 85% catch rate in Part B is an assumption. Part A redraws transactions, although one customer's payments are alike, so its intervals are too narrow. Redrawing customers gives about 0.43 to 0.68 for the 3-epoch model (`solutions/ch73_fraud_measurement/extensions.py`), and the interval on the difference still includes zero. Part D redraws customers. Part D leaves out the mule accounts. The lab has no real customers, no seasonal swings and no operations team that can stop a test.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say why the paired interval is narrower than the two separate ones.
- [ ] I can say why power depends on frauds, not transactions.
- [ ] I can say why the once-at-the-end A/A rate is 8.0% rather than 5%.

### 73.8 Exercises and review questions: Recall the method, measure the width, extend the lab

The answers are under Chapter 73 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. How do you compute a bootstrap confidence interval for PR-AUC?
2. Why compare two models with a paired bootstrap?
3. What is power, and what limits it in a fraud experiment?

*Apply*

4. In Table 73.1 the 3-epoch interval runs from 0.468 to 0.644 and the paired difference is +0.007. How wide is the interval, and what fraction of that width is the difference?

*Extend the lab*

5. Put a paired interval on Chapter 71's promotion: seed 10 against seed 0 on days 30 to 37.
6. Run an A/A test per customer instead of per transaction. What share is significant, and what does it say about the set-up?
7. Look every day but require p below 0.05/30 at each look. What share of A/A tests is significant now?

*Diagnose*

8. A team runs a two-week test, sees the new model catch 2 more frauds than the old one among 40 in all, and declares it better. Find the error.

*Interview question*

9. "Product wants a two-week A/B test of the new fraud model. How do you design it, and what would you tell them about what it can show?"

*Check two groups*

10. Run the lab with `--quiet 15`, so that a quiet customer is one with fewer than 15 transactions. How do the gap in false alarms and its interval change, and what would you tell a manager who says the wider gap proves the model is unfair?

*Write your own*

11. Write ten measurements of your own, such as minutes waited for a bus, on ten slips of paper. Draw a slip and put it back, ten times, and note the mean. Repeat twenty times. Drop the lowest and highest means and report the interval. Would it support changing your route?

### 73.9 Design record: A decision record for measuring a model change

Table 73.3 turns down the two-week test, because 683 frauds in each arm take about 199 days to arrive. Put your own frauds a day, and the smallest gain worth having, into the Appendix A template before anyone proposes a length for a test.

**Table 73.3.** Decision record for measuring a model change

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Reporting | Every metric with a bootstrap interval, and a paired interval for a comparison | The paired interval for 6 minus 3 epochs ran from -0.047 to +0.053, so the gain of 0.007 was not shown (from the lab) | A longer test period gives more frauds |
| Online test size | Size by frauds per arm, and use false alarms and latency as guardrails | Detecting 90% against 85% needs 683 frauds per arm, about 199 days; power after 14 days is 13% (from the lab) | The expected gain is larger, as with 95% against 85% (about 41 days) |
| Unit of analysis | Randomise and analyse by customer | Per transaction, 8.0% of A/A tests were significant; per customer, 3.5% (from the lab and the answer-key extensions) | One customer can be split across arms |
| Looks at the data | Fix the looks in advance and correct each one | Daily looks at p below 0.05 gave 31.5% false alarms; p below 0.05/30 gave 1.5% (from the lab and the answer-key extensions) | A planned sequential design replaces the correction |

### 73.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Real experiment platforms assign customers by a salted hash, log the assignment, and compute intervals for every metric by default. Fraud is rare, so most teams run models in shadow mode first, scoring live traffic without acting, and compare offline over a long period before any online test. Agree the decision rule and the stopping rule before the test starts, and record them with the result.

*Review checklist.*

- Does every reported metric have an interval, and every comparison a paired interval?
- Was the number of frauds, and so the duration, worked out before the test?
- Are customers randomised and analysed as the unit?
- Has an A/A test shown that the set-up is honest?
- Are the looks fixed in advance, with the error rate corrected for them?
- Do guardrail metrics, such as false alarms and latency, run alongside the fraud metric?
- Are false alarms reported by customer group, with counts?

*Failure stories.* The lab ran 200 A/A tests, with the same model in both arms. Stopping at the first p below 0.05 in daily looks called 31.5% of them significant, against the 5% expected (from the lab, default seed).

*Last checked.* December 2026. The authors, title, publisher and year of the book on the bootstrap were checked, and so was the subject of chapter 19 of the book on experiments.

*Further reading.* Bradley Efron and Robert J. Tibshirani, *An Introduction to the Bootstrap*, Chapman and Hall, 1993. Ron Kohavi, Diane Tang and Ya Xu, *Trustworthy Online Controlled Experiments*, Cambridge University Press, 2020, chapter 19 (the A/A test).

### 73.11 Summary: Report intervals, size tests by frauds and plan the looks

- Report every metric with an interval; compare models with a paired interval.
- Size experiments by the number of frauds they will see; use false alarms and latency as faster guardrails.
- Randomise and analyse by customer, run an A/A test, and decide in advance when to look.

## Chapter 74: Integration: latency, fallbacks and safe rollout

*Needs: Chapters 67 to 73. You will meet: tail percentile, shadow deployment, error budget. Time: about 1 hour to read, 1 hour for the lab.*

![A customer with banknotes in one hand waits at an office counter and watches an hourglass whose top half is nearly empty. Behind the counter a guard is still searching an open bag.](../figures/illustrations/out/74.svg)

**Opening picture.** The bag check stands for the fraud check. The sand is nearly gone, the check is not finished, and the customer waits.

### 74.1 The problem: A check that runs late must still be answered

The model is ready; now it must sit in the payment path. A customer sending money waits while the fraud check fetches features and scores the transaction. Most checks take milliseconds; some take far longer. The team must decide how long a payment waits, what happens when the check is late, how to replace the model without hurting customers, and how to promise a level of service. Each decision has a cost that can be measured before launch. What should happen to a check that runs late, and how can a faulty new version be caught before customers find it?

### 74.2 Learning goals: Read the tail, choose a fallback and roll out safely

By the end of this chapter you will be able to:

- read a latency distribution by its tail, not its median;
- choose a timeout and a fallback by what late requests actually are;
- compare a canary with a shadow deployment for catching a faulty version;
- set a latency service level objective (SLO) and read an error budget;
- explain why a new model version must ship with its own threshold.

### 74.3 Core ideas: Tail latency, timeouts and fallbacks, shadow rollout and error budgets

**Tail percentile.** The latency that the slowest few requests see, read as the 99th or 99.9th percentile, not the median. A check that is 18 ms at the median can be 300 ms at the 99th percentile, because a few requests miss the cache and go to the database. Every payment pays the check's latency, so the tail sets the experience.

*Timeouts and fallbacks.* A payment cannot wait forever: after a timeout it must be allowed, held, or decided another way, such as by rules. Which is best depends on what the late requests are. Here they are first payments to new recipients, whose features are not cached yet, and that is where fraud concentrates.

Figure 74.1 gives the price of each choice for the 3.3% of checks that are late.

![A payment from a phone reaches the payment service, which asks the fraud model and waits at most 100 milliseconds. In 96.7% of checks the score comes in time and decides. In the 3.3% that are late, which hold 19 of the 103 frauds, a stated fallback decides. Total cost: no timeout, so wait 234,800, decide by the rules 597,800, hold 1,078,800, allow 2,236,600 shillings.](../figures/part7/figure_74_1.svg)

**Figure 74.1.** The payment waits for the model only up to the timeout, then uses a stated fallback. Of the three fallbacks, deciding by the rules costs least; allowing late payments costs most, because 19 of the 103 frauds are among them. Source: lab ch74_fraud_integration, `python -m labs.ch74_fraud_integration.integration_lab`, default seed.


*Canary.* A canary gives the new version to a small share of customers and compares the groups; because the groups are different people and alerts are rare, it is slow to see a problem.

**Shadow deployment.** Running the new version on all traffic without acting on it, and comparing its decisions with the old version's on the same transactions: a paired comparison (Chapter 73), far more sensitive than a canary.

*Service level objectives.* An objective such as "95% of checks answered by the model within 100 ms" allows 5% of checks to miss.

**Error budget.** The share of checks that an objective allows to miss; when it runs low, reliability work comes before new features.

*Takeaway.* Plan for the late check with a stated fallback chosen by cost, test new versions in shadow before a canary, and let the error budget decide when reliability comes first.

### 74.4 Worked example: The 3% of checks that are late hold a fifth of the frauds, so failing open costs ten times as much

The check on days 30 to 44 with a 100 ms timeout: 1,799 of 54,246 checks (3.32%) are late, and 19 of the 103 frauds are among them. Allowing a payment whose check is late is called failing open (Chapter 37). The cost of each choice for the late checks (model threshold 0.030, 500 per honest transaction flagged), in Table 74.1:

**Table 74.1.** Four ways to treat a late check

| Late checks are | Frauds caught | Honest flagged or held | Cost |
| --- | --- | --- | --- |
| waited for (no timeout) | 97 | 280 | 234,800 |
| allowed | 79 | 204 | 2,236,600 |
| held for review | 98 | 1,984 | 1,078,800 |
| decided by the rules | 94 | 443 | 597,800 |

Failing open looks harmless because only 3% of checks are late, but those 3% hold almost a fifth of the frauds: it costs nearly ten times as much as waiting.

*Steps to check the table.*

1. Take the cost of allowing late checks from Table 74.1, 2,236,600, and of waiting, 234,800.
2. Subtract: 2,236,600 − 234,800 = 2,001,800 more.
3. Divide: 2,236,600 / 234,800 is about 9.5, nearly ten times as much.

*Try it with.* Holding costs 1,078,800 and the rules 597,800. How many times as much as the rules does holding cost?

### 74.5 Trade-offs in practice: Timeout length, fallback, canary or shadow, SLO strictness

- *Timeout length.* A longer timeout means fewer fallbacks and slower payments; the product decides how long a customer will wait. Choose a longer timeout when customers tolerate a wait; choose a short one when payments must feel instant and the fallback is cheap.
- *Fallback.* Rules are cheap and always available; holding is safe but costly in customer friction. Allowing adds no friction, but it loses the most money here and rewards fraudsters who learn to make checks slow.
- *Canary or shadow.* A canary tests the real effect on customers; shadow mode finds differences quickly but needs double the scoring capacity. Run a shadow first when capacity allows double scoring; choose a canary alone when it does not, and accept days of waiting.
- *SLO strictness.* A tighter SLO forces more reliability work; a looser one lets problems hide.

### 74.6 Common mistakes: Five ways to hurt customers or miss a faulty version

- *Reporting the median.* Report p99 and p99.9.
- *Failing open by default.* Measure what late requests are first.
- *Shipping a model without its threshold.* A new version's scores mean something new.
- *Judging a canary by early noise.* Use a proper test, decided in advance, and an A/A check.
- *An SLO no one acts on.* The error budget must change priorities when it runs out.

### 74.7 The lab: The check in the payment path

*Goal.* Simulate the check's latency and compare fallbacks; catch a faulty version with a canary and in shadow; measure an SLO and its error budget.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch74_fraud_integration/integration_lab.py`. Each check's latency is a feature lookup (8 ms typical), the model and the network. A lookup misses the cache 0.2% of the time, or 30% of the time for a first payment to a recipient, and a miss adds 50 to 400 ms. The model and threshold are Chapter 67's. Version 2 is the class-weighted model shipped with version 1's threshold.

The shadow comparison, on the same transactions:

```python
def shadow(new, z_stop=3.29):
    """The new version scores every transaction without acting. Every hour,
    compare decisions on the same transactions: b = only the new version
    alerts, c = only the old one; stop when |b - c| / sqrt(b + c) > z_stop."""
    st = setup()
    txns, old, thr = st["d"]["test"]["txns"], st["s"], st["thr"]
    ends = set(hourly(txns))
    b = c = 0
    for i, x in enumerate(txns):
        b += new[i] >= thr and old[i] < thr
        c += old[i] >= thr and new[i] < thr
        if i in ends and b + c and abs(b - c) / math.sqrt(b + c) > z_stop:
            return int(x.t) - 30 * 24 + 1
    return None
```

*Steps.*

1. Run `python -m labs.ch74_fraud_integration.integration_lab`.
2. Part A: read the latency percentiles, how many late checks are frauds, and the cost of each fallback.
3. Part B: compare the hours each check takes to stop version 2, and whether it stops changes it should not.
4. Part C: read the SLO compliance by day and the error budget used.
5. Wait longer and use a bigger canary: `--timeout-ms 300 --canary-share 0.2`.

*Results to expect.* Table 74.2 gives the results (from the lab, default seed).

**Table 74.2.** Lab results: the check in the payment path

| Run | Result |
| --- | --- |
| Part A, latency | p50 17.7 ms, p99 322.6 ms, p99.9 409.3 ms |
| Part A, 100 ms timeout | 1,799 late (3.32%), 19 frauds; costs: wait 234,800, allow 2,236,600, hold 1,078,800, rules 597,800 |
| Part B, alerts at version 1's threshold | version 1: 377 (97 frauds); version 2: 661 (103); reseeded: 312 (84) |
| Part B, 5% canary | version 2 stopped after 159, 88 and 63 h; no change never stopped |
| Part B, shadow | version 2 stopped after 13 h; reseeded after 157 h |
| Part C, SLO 95% within 100 ms | day 37: 85.702%; other days 95.613% or better; 81% of the budget used, 16 points by the incident |
| `--timeout-ms 300 --canary-share 0.2` | 656 late (1.21%), 5 frauds; rules fallback 346,800; 20% canary 108, 92, 63 h; budget 29% used |

The late checks are the risky ones, so what happens to them matters as much as how many there are. Shadow mode stops the faulty version in half a day; the canary takes days. The reseeded model is caught too: it raises fewer alerts and catches 13 fewer frauds, a real difference. Most of the error budget goes on everyday cache misses, not the incident.

*When your result differs.* Latencies, models and the incident are generated from fixed seeds, so Table 74.2 must match exactly. If it differs, check that Chapter 67's model and threshold are unchanged; if only the last row differs, check `--timeout-ms 300 --canary-share 0.2`.

*Limits of the lab.* Latency is simulated from a simple cache-miss rule on one machine, and one incident on day 37 is built in. Real services have queues, retries, several dependencies and traffic that changes by the hour.

Figure 74.2 compares the shadow run with three canary splits; a bar's length is the hours until the check stopped version 2.

![On the left, twenty customers in each of two panels: in shadow, version 2 scores payments from all twenty without acting; in a 5% canary it serves one of the twenty. On the right, bars from zero show how long each took to stop the faulty version 2: shadow 13 hours; the canary 159, 88 and 63 hours with three different splits of the customers.](../figures/part7/figure_74_2.svg)

**Figure 74.2.** Shadow stopped version 2 after 13 hours; a 5% canary needed 63 to 159 hours, depending on which customers were chosen. Shadow is quicker because version 2 scores every customer's payments, not one in twenty. Source: lab ch74_fraud_integration, `python -m labs.ch74_fraud_integration.integration_lab`, default seed.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say why allowing late payments costs so much.
- [ ] I can say why shadow mode is faster than the canary.
- [ ] I can say what spent most of the error budget.

### 74.8 Exercises and review questions: Recall the tail, price a timeout, extend the lab

The answers are under Chapter 74 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Why does tail latency matter more than median latency for a check in the payment path?
2. What are the choices when the check is late, and how do you choose?
3. What is the difference between a canary and a shadow deployment?

*Apply*

4. In Table 74.1 allowing late checks costs 2,236,600 and waiting costs 234,800. How much more is that, and how many times as much?

*Extend the lab*

5. Try timeouts of 50, 100, 200, 300 and 500 ms with the rules fallback. How do lateness and cost change?
6. Fetch the recipient's features when the payment form opens, so a first payment misses the cache only 2% of the time. What happens to lateness, cost and the error budget?
7. Give version 2 its own threshold, chosen to raise as many alerts as version 1. How many frauds does it catch, and does the shadow comparison stop it?

*Diagnose*

8. A team sets the timeout from the median latency of the check, because the median is well under the budget. Find the error.

*Interview question*

9. "Design how the fraud model plugs into the payment flow: latency budget, failure handling, and how you roll out a new version safely."

*Write your own*

10. Choose a check at work or school that sometimes comes late, such as confirming a bank payment. Set a time limit and a target, say 95% on time. For one month, price three fallbacks (allow, hold, use a rule), choose one and give the share of the error budget used.

### 74.9 Design record: A decision record for the check in the payment path

Late checks go to the rules in Table 74.3, at 597,800 against 2,236,600 for allowing them. Repeat that comparison with your own timeout and your own price for a held payment; the template is in Appendix A.

**Table 74.3.** Decision record for the check in the payment path

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Timeout and fallback | A 100 ms timeout, with the rules deciding late checks | Waiting costs 234,800, allowing 2,236,600, holding 1,078,800 and the rules 597,800; a 300 ms timeout cuts the rules' cost to 346,800 (from the lab and the answer-key extensions) | The product changes how long a customer will wait, or late checks stop being the risky ones |
| Latency | Report p99 and p99.9; fetch the recipient's features when the payment form opens | p50 is 17.7 ms but p99 is 322.6 ms; prefetching leaves 213 checks late and cuts the cost to 239,300 (from the lab and the answer-key extensions) | The feature store or the cache changes |
| Rollout | Shadow first, then a canary with automatic rollback | Shadow stopped version 2 after 13 hours; a 5% canary took 159, 88 and 63 hours (from the lab) | Scoring capacity cannot be doubled for shadow mode |
| Threshold | Ship every model version with its own threshold | Version 2 on version 1's threshold raised 661 alerts against 377; on its own threshold of 0.628 it raised as many and caught 99 frauds (from the lab and the answer-key extensions) | The model's score scale changes |
| Service level | 95% of checks answered by the model within 100 ms, with the budget watched | Day 37 reached 85.702%; 81% of the budget went, most of it on everyday cache misses (from the lab) | The chronic causes are fixed and the objective can tighten |

### 74.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Real systems add load balancers that retry slow requests, which can double the load on a struggling service. They also add circuit breakers that stop calling a failing dependency, and a deployment tool that moves traffic in steps and rolls back on a signal. Alert on the budget's burn rate, not on single slow requests, and review each fallback's cost at the product's own prices.

*Review checklist.*

- Is latency reported by its tail (p99 and p99.9), not by the median?
- Has a timeout been chosen, and has the fallback been chosen by measuring what late requests are?
- Does each model version ship with its own threshold?
- Is a new version run in shadow on the same traffic before any customer sees it?
- Is there a service level objective, and does an empty error budget change priorities?
- Does the fallback keep working when the model service is down?

*Failure stories.* In the lab, 3.32% of checks were late at a 100 ms timeout, yet they held 19 of the 103 frauds. Allowing them through cost 2,236,600 against 234,800 for waiting (from the lab, default seed).

*Further reading.* Betsy Beyer, Chris Jones, Jennifer Petoff and Niall Richard Murphy (eds.), *Site Reliability Engineering*, O'Reilly, 2016, chapter 4 (service level objectives). Jeffrey Dean and Luiz André Barroso, "The Tail at Scale", *Communications of the ACM* 56(2), 2013.

*Last checked.* December 2026. Checked: authors, titles and years of both readings, and the title of chapter 4.

### 74.11 Summary: Budget for the tail, ship each model with its threshold and test new versions in shadow

- Budget for tail latency; choose the timeout's fallback by measuring what late requests are.
- Ship each model with its threshold; compare versions in shadow on the same traffic, then canary with automatic rollback.
- Set SLOs with error budgets, and fix what keeps spending them.

## Chapter 75: Monitoring and retraining

*Needs: Chapters 66 to 74. You will meet: population stability index, label maturity. Time: about 1 hour to read, 1 hour for the lab.*

![A guard stands beside the closed front gate of a compound and looks away to the left. Behind him, on the right, a man with a bag walks in along a new path through a gap in the hedge.](../figures/illustrations/out/75.svg)

**Opening picture.** The guard stands for the fraud check. The gate is quiet, so all seems well, but a new path goes round it and nobody watches.

### 75.1 The problem: A model can lose recall while every dashboard stays green

The model went live on day 30 and worked. On day 45 the takeover gangs changed their habits. Instead of moving the money within hours of the subscriber identity module (SIM) swap, they wait between half a day and two days. Often the swap is no longer "in the last 24 hours" when the money moves. Nothing breaks, no error is logged, and the dashboards stay green. Which signal would have shown the change, how soon, and would retraining have fixed it?

### 75.2 Learning goals: Choose signals, read delayed labels and retrain with care

By the end of this chapter you will be able to:

- compute the population stability index (PSI) for inputs and scores;
- explain why input drift can miss a change in a rare class and alarm on a harmless one;
- measure performance as labels arrive, and say how mature each figure is;
- compare retraining policies on the same days;
- recognise when a feature, not more data, is what is missing.

### 75.3 Core ideas: Drift scores, delayed labels, retraining and the feature that changed meaning

**Population stability index.** A score of how far the share of values in each bin today has moved from the share at training time (PSI); above 0.2 is commonly read as a large shift.

*Drift monitoring.* PSI needs no labels, so it is available at once. But fraud is two transactions in a thousand: a change in how fraudsters behave hardly moves any input distribution, while ordinary changes in honest behaviour can move them a lot.

*Performance monitoring with delayed labels.* Recall and losses are what matter, and they need labels, which arrive days or weeks later. A recall figure for last week uses only the frauds reported so far, which are the quickly reported kinds.

**Label maturity.** The share of a period's frauds that have been reported so far; show each recall figure with it and revise the figure as labels arrive.

Figure 75.1 sets the early signal above the late one. Days run across; the upper chart gives the score's daily PSI (no unit) and the lower one recall in %.

![Two charts share a scale of days 30 to 60. The upper one shows the daily drift of the score, known the same day: it never passes 0.068, far below the 0.2 that is commonly read as a large shift. The lower one shows recall for each 5-day window of transactions, counting only the frauds reported within 3 days of its end: 95% for days 30 to 34, when 20 of 39 frauds were reported, 100% for days 35 to 39, when 12 of 24 frauds were reported, 100% for days 40 to 44, when 21 of 40 frauds were reported, 58% for days 45 to 49, when 26 of 52 frauds were reported, 62% for days 50 to 54, when 32 of 46 frauds were reported, 32% for days 55 to 59, when 31 of 45 frauds were reported. A dotted line marks day 45, when the gangs changed their habits.](../figures/part7/figure_75_1.svg)

**Figure 75.1.** Score drift is known the same day but stays quiet after the gangs change; recall falls, and is known only after labels arrive. Each recall bar counts only the frauds reported by the day shown, so it is an early figure; Table 75.1 gives the final ones. Source: lab ch75_fraud_monitoring, `python -m labs.ch75_fraud_monitoring.monitor_lab`, default seed.


*Retraining.* Retraining on recent data lets the model learn new patterns, but only patterns its features can express and only once examples have been reported. Waiting for labels to mature makes training data complete but old; using fresh labels makes it current but incomplete.

*Which feature changed meaning.* When performance falls for one kind of fraud, ask what that kind now looks like. Here swap\_24h stopped describing takeovers; a 72-hour version does.

*Takeaway.* Treat a drift score as a question and not an answer, show every recall figure with its label maturity, and when one kind of fraud slips, ask which feature stopped describing it.

### 75.4 Worked example: Recall fell from 97% to 38% while no input drifted for that reason

Version 1's recall by 5-day window, as known three days after the window ends and after all labels have arrived, in Table 75.1:

**Table 75.1.** Recall known after 3 days and final, by 5-day window

| Transactions on days | Known 3 days later | Final | Takeovers caught (final) |
| --- | --- | --- | --- |
| 30 to 34 | 19/20 = 95% | 38/39 = 97% | 14/14 |
| 35 to 39 | 12/12 = 100% | 21/24 = 88% | 5/5 |
| 40 to 44 | 21/21 = 100% | 38/40 = 95% | 13/13 |
| 45 to 49 | 15/26 = 58% | 39/52 = 75% | 9/20 |
| 50 to 54 | 20/32 = 62% | 31/46 = 67% | 13/25 |
| 55 to 59 | 10/31 = 32% | 17/45 = 38% | 7/25 |

One entry sits on the edge: 20/32 is exactly 62.5%, which the lab prints as 62%. The early figures are rough, but the fall after day 45 is visible within days, and the takeover column says where it comes from. Over the same days no input's PSI moved for this reason.

*Steps to check the table.*

1. Take the window of days 55 to 59: 10/31 known after 3 days, 17/45 final.
2. Divide each: 10 / 31 is about 32%, and 17 / 45 is about 38%.
3. Subtract the final recall from the first window, 97%, to get the fall: 97 − 38 = 59 points.

*Try it with.* In the window of days 50 to 54, 20 of 32 known frauds were caught after 3 days and 31 of 46 at the end. Compute both recalls and the gap between them.

### 75.5 Trade-offs in practice: Drift alarms, label freshness, retraining schedule, retrain or redesign

- *Drift alarms.* Cheap and immediate, but they alarm on harmless changes and miss rare-class changes; use them to investigate, not to page someone. Choose this when you need a cheap early look at inputs; do not choose it to catch a change in a rare class.
- *Fresh or mature labels.* Fresh labels show new patterns sooner; mature labels are complete. The best choice depends on how fast fraud changes and how late it is reported. Choose fresh labels when fraud changes faster than reports arrive; choose mature labels when reports arrive quickly and patterns are stable.
- *Scheduled or triggered retraining.* A schedule is predictable; triggers react faster but need trustworthy signals.
- *Retrain or redesign.* More data cannot teach a model a pattern its features cannot express.

### 75.6 Common mistakes: Five ways to read a green dashboard as a healthy model

- *Treating no drift as no problem.* A rare class can change without moving any input.
- *Paging on PSI.* Alarms on harmless drift teach people to ignore alarms.
- *Reporting immature recall as final.* Show how many labels each figure rests on.
- *Retraining on mature labels only* when the world is changing fast.
- *Retraining blindly.* Check the retrained model like any new version (Chapters 71 and 74).

### 75.7 The lab: Three ways to watch the model

*Goal.* Watch version 1 on days 30 to 59 by input drift and by delayed recall, and compare three retraining policies on days 45 to 59.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch75_fraud_monitoring/monitor_lab.py`. Version 1 is trained on days 0 to 29 and uses the threshold 0.030 from Chapter 67. PSI uses ten bins from the training days' deciles. Retraining every 5 days uses all days so far with the labels reported so far; the new feature swap\_72h is true when the SIM was swapped in the 72 hours before.

Recall as known at the time, and final:

```python
def part_b(window=5, lag=3):
    """Recall of version 1 per 5-day window of transactions: as known `lag`
    days after the window ends (only frauds reported by then), and final.
    Also takeovers caught, final."""
    st = deployed()
    txns, s = st["d"]["test"]["txns"], st["s"]
    out = []
    for w0 in range(30, 60, window):
        frauds = [(x, p) for x, p in zip(txns, s) if x.fraud and w0 <= x.day < w0 + window]
        known = [(x, p) for x, p in frauds if x.reported_at <= (w0 + window + lag) * 24]
        tk = [(x, p) for x, p in frauds if x.fraud_kind == "takeover"]
        out.append((w0, len(known), sum(p >= THRESHOLD for _, p in known), len(frauds),
                    sum(p >= THRESHOLD for _, p in frauds), len(tk),
                    sum(p >= THRESHOLD for _, p in tk)))
    return out
```

*Steps.*

1. Run `python -m labs.ch75_fraud_monitoring.monitor_lab`.
2. Part A: read which inputs drift, why, and which alarms fire.
3. Part B: compare recall known three days after each window with the final recall, and the takeovers caught.
4. Part C: compare the cost of keeping version 1, retraining every 5 days, and retraining with swap\_72h.
5. Lower the alarm level, wait longer for labels and retrain once: `--alarm 0.1 --lag 7 --every 15`.

*Results to expect.* Table 75.2 gives the results (from the lab, default seed).

**Table 75.2.** Lab results: three ways to watch the model

| Run | Result |
| --- | --- |
| Part A, PSI | score max 0.048 before day 45, 0.068 after; swap\_24h at most 0.004; new\_recipient 0.181 and 0.231 |
| Part A, first payments | 24.8% of transactions on days 0 to 29, 11.4% on 30 to 44, 9.3% on 45 to 59 |
| Part A, alarms at 0.2 | new\_recipient on days 50, 51, 56 and 59 only |
| Part B | recall known 3 days later: 95%, 100%, 100%, then 58%, 62%, 32%; final 97%, 88%, 95%, then 75%, 67%, 38% |
| Part C, keep version 1 | cost 1,492,300; 87 caught, 239 honest flagged; takeovers 29 of 70 |
| Part C, retrain every 5 days | cost 1,446,500; 92 caught, 334 honest flagged; takeovers 33 of 70 |
| Part C, retrain + swap\_72h | cost 1,216,700; 100 caught, 327 honest flagged; takeovers 41 of 70 |
| `--alarm 0.1 --lag 7 --every 15` | new\_recipient alarms on 29 of 30 days; retraining once costs 1,174,800; with swap\_72h 1,779,500 (15 takeovers) |

The only drift alarm is about a harmless change; recall, even read early, shows the real one. Retraining helps a little; the new feature helps more, once the new pattern is in the training data. Yet one retraining on day 45, without the new feature, cost least of all: 1,174,800. On 15 days of fraud such gaps may be luck, so compare policies over a longer period, with intervals (Chapter 73).

*When your result differs.* The data and models use fixed seeds, so Table 75.2 must match exactly. If it differs, check that Chapter 67's threshold of 0.030 is unchanged; if only the last row differs, check `--alarm 0.1 --lag 7 --every 15`.

*Limits of the lab.* The change on day 45 is built into the generated data, and one takeover pattern stands for all the ways fraud can shift. Real systems have several changes at once, noisier labels and people who review alerts.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say why new\_recipient drifts and why it does not matter.
- [ ] I can say why the early recall figures differ from the final ones.
- [ ] I can say why swap\_72h failed when the model was retrained only on day 45.

### 75.8 Exercises and review questions: Recall the signals, read a window, extend the lab

The answers are under Chapter 75 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. How is PSI computed, and what does a large value mean?
2. Why did input drift miss the change on day 45?
3. Why must recall be reported with its label maturity?

*Apply*

4. In Table 75.1 the window of days 45 to 49 shows 15/26 known after 3 days and 39/52 final. How many of the 52 frauds were still unreported after 3 days, and by how many percentage points did recall rise?

*Extend the lab*

5. Count version 1's alerts per day before and after day 45. Could alert volume alone have raised the alarm?
6. Retrain every 5 days, but only on days whose labels are at least 14 days old. How does it compare?
7. Compare takeovers caught per window by version 1 and by retraining with swap\_72h. When does the new feature start to help?

*Diagnose*

8. A team watches input drift and sees no alarm on day 45, so it concludes the model is healthy although recall has fallen. Find the error.

*Interview question*

9. "How would you monitor a fraud model in production, and how would you decide when and how to retrain it?"

*Write your own*

10. Choose something at a farm, shop or school that could go wrong unnoticed, such as eggs going bad. Name an input, an output and an outcome to watch, and when each is known. Set one alarm limit, try it on four weeks of figures, and say who acts.

### 75.9 Design record: A decision record for monitoring and retraining

Retraining only on mature labels cost 1,835,800, more than never retraining at all (1,492,300), so Table 75.3 accepts fresh labels that are incomplete. Where reports arrive within hours the choice may differ: write your own reporting delay beside that row (template in Appendix A).

**Table 75.3.** Decision record for monitoring and retraining

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Drift alarms | Use PSI to start an investigation, never to page someone | At 0.2 the only alarm was new\_recipient on 4 days, a harmless change; at 0.1 it fired on 29 of 30 days (from the lab) | A drift measure is shown to track loss for this model |
| Performance report | Recall by fraud kind, shown with its label maturity | Recall known after 3 days read 58%, 62% and 32% against final 75%, 67% and 38% (from the lab) | The reporting delay changes |
| Retraining | Retrain on fresh labels through the registry and a shadow check | Keeping version 1 cost 1,492,300; retraining once, on day 45, cost 1,174,800; retraining every 5 days cost 1,446,500; retraining only on mature labels cost 1,835,800 (from the lab and the answer-key extensions) | Fraud changes faster or slower than reports arrive |
| Feature fix | When one kind of fraud slips, look for the feature that changed meaning | Retraining with swap\_72h cost 1,216,700 and caught 41 of 70 takeovers against 29 (from the lab) | The new pattern is not yet in the training data |

### 75.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Real systems add a case-management tool whose reviewers' decisions become labels at once, customer reports that arrive weeks later, and chargebacks that settle months later; each has its own delay and bias. Keep a sample of transactions that the model would have blocked but were allowed, if the product can bear it, so that recall can be measured without waiting. Record every retraining run in the runs log and promote the new version only through the promotion check (Chapter 71).

*Review checklist.*

- Are inputs, scores and outcomes all monitored, not inputs alone?
- Is each recall figure shown with its label maturity?
- Is recall reported by fraud kind and by report date?
- Is PSI used to investigate, not to page?
- Is a retrained model checked like any new version, in shadow, before it serves?
- When one kind of fraud slips, is there a step that asks which feature changed meaning?

*Failure stories.* In the lab, the only drift alarm was about a harmless change (new\_recipient), while the PSI of swap\_24h never passed 0.004. Meanwhile fewer takeovers were caught, until the final recall for days 55 to 59 was 38% (from the lab, default seed).

*Last checked.* December 2026. The authors, titles, journals and years of both papers were checked. This chapter names no tool version or price.

*Further reading.* João Gama, Indrė Žliobaitė, Albert Bifet, Mykola Pechenizkiy and Abdelhamid Bouchachia, "A Survey on Concept Drift Adaptation", *ACM Computing Surveys* 46(4), 2014. Andrea Dal Pozzolo and others, the 2018 paper on realistic fraud detection with delayed labels, *IEEE Transactions on Neural Networks and Learning Systems* 29(8).

### 75.11 Summary: Drift scores start questions, recall by kind answers them and a new feature fixes what data cannot

- Drift monitoring is cheap and fast but blind to rare-class change; use it to investigate.
- Monitor outcomes by fraud kind, with label maturity shown, and the frauds customers report that the model missed.
- Retrain on fresh labels through the registry and shadow checks; when one kind of fraud slips, look for the feature that changed meaning.

## Chapter 76: Serving at scale

*Needs: Chapters 66 to 75. You will meet: offered load, micro-batching, quantisation. Time: about 1 hour to read, 1 hour for the lab.*

![Two views of the same small ferry at the end of the same wooden jetty on a lake. On the left, under a high noon sun, a packed queue fills the jetty. On the right, with the sun low over the hills, the jetty is empty.](../figures/illustrations/out/76.svg)

**Opening picture.** The ferry stands for a service. Sized for the average hour, it is idle in the evening and leaves a crowd waiting at noon.

### 76.1 The problem: A service that is fine at the average can be slow at the peak

The lab network has 3,240 customers (3,200 ordinary ones and 40 mule accounts); the real service has millions, and its busiest hour sets the bill. The team must decide how many machines the fraud check needs, whether to score requests one at a time or in batches, and whether a smaller, 8-bit version of the model is safe to run. How many machines does the busiest hour need, and can batching and an 8-bit model cut that safely?

### 76.2 Learning goals: Size a service, batch its calls and shrink its model with care

By the end of this chapter you will be able to:

- size a service from its peak request rate and the work per request;
- explain why latency rises steeply as load nears capacity;
- use micro-batching to share fixed per-call work, and cap the wait it adds;
- quantise a model to 8-bit integers and count the decisions that change;
- choose quantisation ranges that keep rare, strong signals.

### 76.3 Core ideas: Capacity from the peak, micro-batching, quantisation and rare signals

*Capacity from the peak.* Requests per second at the busiest time, times the work per request, divided by what one core can do, gives the share of the cores kept busy. The tail latency climbs steeply as that share nears 100%. Plan for the peak with headroom, plus a spare for a failed machine.

**Offered load.** The work that arrives in a period divided by the work the cores can do in it; near 100% the queue grows quickly, and above it the queue grows without limit.

**Micro-batching.** Scoring several waiting requests in one call, with a cap on how long the first one waits, so that they share the fixed cost of the call. Parsing, fetching features and setting up the model are paid once per call, not once per request. A request may wait for company, so batching needs a cap on the wait.

Figure 76.1 counts the fixed work for three requests, first apart and then together.

![An example with 3 requests. Scored one call each, every call pays 1.5 ms of fixed work and 0.1 ms for its request, 4.8 ms in all. Held in a queue until 8 have arrived or 2 ms have passed, the 3 go in one call that pays the fixed work once, 1.8 ms in all. In the lab, on 2 cores at 1,039 checks a second, the load falls from 82.9% to 30.5% and the 99th-percentile latency from 11.2 to 4.1 ms.](../figures/part7/figure_76_1.svg)

**Figure 76.1.** Waiting up to a short window lets requests share the fixed cost of one model call. The upper part is an example with three requests; the loads are from the lab. Source: lab ch76_fraud_serving, `python -m labs.ch76_fraud_serving.serving_lab`, default seed.


**Quantisation.** Storing weights, and perhaps inputs, as 8-bit integers with a scale makes a model four times smaller than 32-bit floats and lets it use faster integer arithmetic. Each value is rounded, and values outside the chosen range are clipped; what matters is how many decisions change at the operating threshold.

*Ranges and rare signals.* A range that covers 99% of values sounds safe, but in fraud the 1% beyond it holds the evidence. A subscriber identity module (SIM) swap or a new device is rare by nature.

*Takeaway.* Size from the peak with headroom and a spare, batch with a cap on the wait, and judge quantisation by the decisions it changes at the threshold, not by the range it covers.

### 76.4 Worked example: Two cores are enough on paper and comfortable only with batching

The busiest hour of the lab network has 404 checks. Scaled to 30 million customers that is 404 × 30,000,000 / 3,240 / 3,600, about 1,039 checks a second. Each call costs 1.5 ms of fixed work plus 0.1 ms per request. Table 76.1 gives the result:

**Table 76.1.** Offered load and p99 latency by core count and batching

| Plan | Offered load | p99 latency |
| --- | --- | --- |
| 2 cores, one request a call | 82.9% | 11.2 ms |
| 3 cores, one request a call | 55.3% | 3.5 ms |
| 4 cores, one request a call | 41.4% | 2.5 ms |
| 2 cores, up to 8 a call within 2 ms | 30.5% | 4.1 ms |

Two cores are enough on paper but slow at the tail; batching makes them comfortable.

*Steps to check the table.*

1. Take the busiest hour: 404 checks, scaled by 30,000,000 / 3,240 and divided by 3,600 seconds, about 1,039 a second.
2. One call costs 1.5 + 0.1 = 1.6 ms, so 1,039 × 1.6 = 1,662 ms of work each second.
3. Divide by what 2 cores can do, 2,000 ms: 1,662 / 2,000 is about 83.1%. The table's 82.9% is measured on simulated random arrivals, which came to slightly fewer checks.

*Try it with.* At 1,039 checks a second and 1.6 ms a call, what offered load do 4 cores carry? Compare it with the table.

### 76.5 Trade-offs in practice: Headroom, batch size, smaller models, scale up or out

- *Headroom against cost.* Spare capacity absorbs peaks and failures; it costs money every hour it is idle. Choose more headroom when a missed payment is costly or a machine can fail at the peak; choose less when traffic is steady and a short slowdown is cheap.
- *Batch size and wait.* Bigger batches save more work at high traffic; the wait cap bounds what a request pays at low traffic. Batch the calls when traffic is heavy and the fixed cost of a call is large; choose single calls when traffic is light or latency is tight.
- *Smaller models.* Quantisation saves memory and time; it must be checked at the threshold, on recent traffic, in shadow (Chapter 74).
- *Scale up or out.* Bigger machines are simple; more machines add resilience and need load balancing.

### 76.6 Common mistakes: Five ways to size or shrink a service wrongly

- *Sizing from the average.* The busiest hour, salary days and holidays decide.
- *Reading utilisation without latency.* At 80% the tail can already be several times the service time.
- *Batching without a wait cap.* At quiet times requests wait for company that never comes.
- *Judging quantisation by average error.* Count changed decisions at the threshold.
- *Percentile ranges for rare flags.* They clip exactly the values that mark fraud.

### 76.7 The lab: Size the service, batch the calls, shrink the model

*Goal.* Size the fraud check for a national service, compare plain and batched serving, and measure what 8-bit quantisation does to decisions.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch76_fraud_serving/serving_lab.py`. Requests arrive at random (Poisson) at the peak rate for 30 simulated seconds and share one queue in front of the cores. The cost per call (1.5 ms fixed, 0.1 ms per request) is an assumption, not a measurement. Part C quantises the Chapter 67 model and scores days 30 to 44 at its threshold, 0.030.

The serving simulation:

```python
def simulate(rate, cores, batch=1, wait_ms=0.0, per_call_ms=1.5, per_item_ms=0.1,
             seconds=30, seed=76):
    """Poisson arrivals at `rate` per second to `cores` workers sharing one
    queue. A free worker takes up to `batch` waiting requests; if fewer are
    waiting it holds the oldest for at most `wait_ms` for more to arrive.
    A call costs `per_call_ms` plus `per_item_ms` per request.
    Returns latencies in ms (queueing + batching + service) and the offered
    load: work divided by what the cores can do while requests arrive. Above
    100% the queue grows without limit."""
    rng = random.Random(seed)
    arrivals, t = [], 0.0
    while t < seconds * 1000:
        t += rng.expovariate(rate / 1000)
        arrivals.append(t)
    free = [0.0] * cores                    # time each worker becomes free (a heap)
    heapq.heapify(free)
    lat, busy, i, n = [], 0.0, 0, len(arrivals)
    while i < n:
        ready = max(heapq.heappop(free), arrivals[i])
        # start when the batch is full or the oldest request has waited wait_ms, never before ready
        full = arrivals[i + batch - 1] if i + batch - 1 < n else float("inf")
        start = max(ready, min(full, arrivals[i] + wait_ms)) if batch > 1 else ready
        j = i + 1
        while j < n and j - i < batch and arrivals[j] <= start:
            j += 1
        service = per_call_ms + per_item_ms * (j - i)
        done = start + service
        busy += service
        lat.extend(done - a for a in arrivals[i:j])
        heapq.heappush(free, done)
        i = j
    return lat, busy / (cores * arrivals[-1])
```

*Steps.*

1. Run `python -m labs.ch76_fraud_serving.serving_lab`.
2. Part A: read the peak rate, and the offered load and p99 latency for 2 to 8 cores.
3. Part B: compare one request a call with batches, and with a long wait.
4. Part C: count the decisions each 8-bit version changes, and their cost.
5. Double the customers and use percentile ranges: `--customers 60000000 --input-range p99`.

*Results to expect.* Table 76.2 gives the results (from the lab, default seed).

**Table 76.2.** Lab results: capacity, batching and an 8-bit model

| Run | Result |
| --- | --- |
| Part A | 1,039 checks a second; 2 / 3 / 4 / 6 / 8 cores: load 82.9% / 55.3% / 41.4% / 27.6% / 20.7%; p99 11.2 / 3.5 / 2.5 / 1.6 / 1.6 ms |
| Part B, 2 cores | one a call: p99 11.2 ms; up to 8 or 32 within 2 ms: load 30.5%, p99 4.1 ms; up to 32 within 10 ms: load 12.0%, mean 8.2 ms, p99 13.1 ms |
| Part C, 8-bit weights | 10 decisions changed; 96 caught, 289 honest flagged; cost 273,900 (float 234,800) |
| Part C, 8-bit weights and inputs, largest-value ranges | 13 changed; 97 caught, 293 honest flagged; cost 241,300 |
| `--customers 60000000 --input-range p99` | 2,078 a second; 2 and 3 cores overloaded (load 165.9%, 110.6%); 4 cores 83.0%, p99 5.9 ms; batching on 2 cores 41.2%, 4.2 ms; 99th-percentile ranges change 85 decisions, cost 817,600 |

Latency stays near the service time until the load is high, then climbs fast; batching cuts the work per request by more than half. An 8-bit model with ranges that cover every training value changes about a dozen of 54,246 decisions; ranges cut at the 99th percentile change 85 and more than triple the cost.

In Figure 76.2 each bar is a number of cores and its length is the offered load in %.

![Five bars from zero to 100% give the offered load at 1,039 checks a second: 82.9% on 2 cores, 55.3% on 3 cores, 41.4% on 4 cores, 27.6% on 6 cores, 20.7% on 8 cores. Under each bar stand its cores and the 99th-percentile latency: 11.2, 3.5, 2.5, 1.6, 1.6 ms. The load on 2 cores is marked as the highest.](../figures/part7/figure_76_2.svg)

**Figure 76.2.** Load falls from 82.9% on 2 cores to 41.4% on 4 and 20.7% on 8. The slowest 1% of checks gain most from the first extra cores and little after that. Source: lab ch76_fraud_serving, `python -m labs.ch76_fraud_serving.serving_lab`, default seed.

*When your result differs.* Arrivals use `seed=76` and the model is Chapter 67's, so Table 76.2 must match exactly. If it differs, check that the cost per call is still 1.5 ms plus 0.1 ms per request; if only the last row differs, check `--customers 60000000 --input-range p99`.

*Limits of the lab.* The cost per call and the random arrivals are assumptions, and each core serves one call at a time. The lab has no network, no retries, no failed machine and no real 8-bit arithmetic to time.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say why 2 cores have a p99 of 11.2 ms although the service time is 1.6 ms.
- [ ] I can say why a 10 ms batching wait raised latency.
- [ ] I can say which features the 99th-percentile ranges clipped, and why that matters.

### 76.8 Exercises and review questions: Recall the ideas, size a service, extend the lab

The answers are under Chapter 76 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. How do you work out how many cores a service needs?
2. What does micro-batching save, and what does it cost?
3. What does quantisation change in a model, and how should you check it?

*Apply*

4. At 1,039 checks a second, 2 cores carry an offered load of 82.9%. What load would 5 cores carry, and what does that tell you about the 6-core and 8-core rows of Table 76.2?

*Extend the lab*

5. Find the fewest cores that keep the p99 at or below 5 ms at 1, 2 and 3 times the busiest hour, with and without batches of 8 within 2 ms.
6. Give the 8-bit model with 99th-percentile ranges its own threshold. Does that recover the cost?
7. With 99th-percentile ranges, count for each feature how many frauds have it clipped.

*Diagnose*

8. A team sizes the fraud service from the average checks a second over the day and plans to run it at 95% offered load. Find the error.

*Interview question*

9. "The fraud service must handle five times today's traffic next year at the same latency. How do you plan it?"

*Write your own*

10. Time a job you can watch, such as fetching medicines at a clinic: the fixed minutes a trip and the minutes an item. For the busiest hour, work out the offered load with one, two and three workers. Then serve several requests a trip, cap the wait, and choose.

### 76.9 Design record: A decision record for serving at scale

Table 76.3 pays for a third core, which takes the load from 82.9% to 55.3%, and accepts 13 changed decisions for a smaller model. The first choice rests on an assumed 1.6 ms a call. Time a call on your own machine before you fill in the Appendix A template.

**Table 76.3.** Decision record for serving at scale

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Capacity | Size for the busiest hour with headroom: 3 cores, one request a call | 2 cores carried 82.9% load with p99 11.2 ms; 3 cores 55.3% and 3.5 ms (from the lab) | Traffic grows; at 60,000,000 customers (2,078 checks a second) 2 and 3 cores were overloaded and 4 cores reached 83.0% (from the lab) |
| Batching | Not yet; if traffic grows, up to 8 requests within a 2 ms wait | On 2 cores the load fell to 30.5% and the p99 to 4.1 ms; a 10 ms wait raised the p99 to 13.1 ms (from the lab) | Quiet-hour latency matters more than cost |
| Quantisation | 8-bit weights and inputs with largest-value ranges, switched on only after a shadow check at the threshold | 13 of 54,246 decisions changed; cost 241,300 against 234,800 for the float model (from the lab) | A feature is added or the threshold moves |
| Ranges | Cover every training value, never a percentile | 99th-percentile ranges changed 85 decisions and cost 817,600; swap\_24h was clipped for 34 of 103 frauds (from the lab and the answer-key extensions) | Training data holds values beyond today's largest |

### 76.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Real traffic is bursty, not smooth: salary days, holidays and retries after an outage arrive together, and a retry storm can lift the load above 100% before autoscaling has started a new machine. Keep headroom for the burst and scale on queue length and latency, not on processor use alone. The cost per call in the lab is an assumption; measure it on the real hardware, with real feature fetches, before sizing anything. Record the quantisation check, the ranges chosen and the decisions changed in the runs log, and promote the smaller model only through the promotion check (Chapter 71) and a shadow run (Chapter 74).

*Review checklist.*

- Is the service sized from the busiest hour, with headroom and a spare machine?
- Is the p99 latency measured at that load, not only the average?
- Does batching have a cap on the wait, and is the quiet-hour latency checked?
- Is the cost per call measured, not assumed?
- Are quantisation ranges set to cover rare, strong values?
- Are decisions changed at the threshold counted on recent traffic, in shadow, before switching?

*Failure stories.* In the lab, 2 cores ran at 82.9% offered load and the p99 latency was 11.2 ms, although the service time is 1.6 ms. Quantising with 99th-percentile ranges clipped swap\_24h for 34 of 103 frauds and more than tripled the cost (from the lab, default seed).

*Last checked.* December 2026. The authors, titles and years of both readings were checked.

*Further reading.* Mor Harchol-Balter, the 2013 Cambridge University Press book on queueing theory applied to computer systems. Benoit Jacob and others, "Quantization and Training of Neural Networks for Efficient Integer-Arithmetic-Only Inference", CVPR 2018.

### 76.11 Summary: Size from the peak, batch with a cap and quantise without clipping the evidence

- Size from the peak with headroom and redundancy, and check the tail latency at that load.
- Batch to share fixed work, with a cap on the wait.
- Quantise with ranges that keep rare signals, and count changed decisions at the threshold before switching.

#### Part 7 closer: Looking back

This part followed one system through every stage, and each stage could have failed on its own.

*Mixed exercise.* A fraud model reports 99.9% accuracy, and fraud is a tiny share of transfers. Why is that not enough, and what would you check instead?

*Answer.* A model that never flags fraud is also almost always right, so accuracy hides the failures that matter (Chapter 67). Check the cost of each kind of mistake, and how many frauds are caught against how many good customers are stopped. Do so on later data than the model was trained on, and only once its labels have had time to arrive (Chapters 66, 68 and 69).

*Next.* Part 8 turns from one system to the habits that make any design trustworthy.
