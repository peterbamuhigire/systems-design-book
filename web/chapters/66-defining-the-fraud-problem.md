---
title: "Defining the fraud problem"
description: "State the problem as a decision, price its mistakes and plan for late labels. A worked example, plain explanations and a lab to run yourself."
chapter: 66
part: 7
needs: [1, 44]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: Chapters [1](ch:1) and [44](ch:44). You will meet: friction cost, label delay. Time: about 1.5 hours to read, 1 hour for the lab.*

![On a street of small shops a woman stares in alarm at her phone, whose screen shows a cross. In front, a man in a jacket walks away from her, looking at a SIM card held between his fingers.](../images/ch66-opening.svg)

**Opening picture.** Her phone has gone silent because her number now works in a stranger’s phone. The next transfer will look like hers.

## 66.1 The problem: Decide in 200 ms whether a transfer is fraud, and learn the truth days later

A mobile-money service moves millions of shillings a day between customers, merchants and agents. Two kinds of fraud cost it and its customers. In an account takeover, a criminal swaps the victim's subscriber identity module (SIM) card and empties the wallet within hours. In a scam, a victim is talked into sending money to a criminal's account. The service wants a system that stops fraud without making honest customers wait or call in.

Before anyone trains a model, the team has to settle what is decided, when, with which actions and at what cost for each mistake. And since a wrong decision looks like a right one at first, how will anyone know which it was?

## 66.2 Learning goals: State the problem as a decision, price its mistakes and plan for late labels

By the end of this chapter you will be able to:

- state a machine learning (ML) problem as a decision, with a time budget and a set of actions;
- put a cost on each kind of mistake and compare policies by total cost;
- explain why some fraud cannot be stopped by checking the customer;
- describe how labels arrive, and how late;
- choose success measures before choosing a model.

## 66.3 Core ideas: The decision, its costs, who is checked and when labels arrive

*The decision.* For every transfer, cash-out and payment, choose an action before the money moves, within the 200 ms or so that the payment allows. The actions are: allow, hold for a check (a call or a personal identification number (PIN) prompt), warn and delay, or block.

Figure 66.1 sets those 200 ms beside the days it takes to learn the truth.

![A phone sends a transfer to the fraud check, which has about 200 milliseconds to choose one of four actions before the money moves: allow, hold for a check, warn and delay, or block. Below, a time line in days. A typical takeover has no label until it is reported 2.0 days after the transaction, and a typical scam none until 8.2 days after it.](../images/ch66-figure-66-1.svg)

**Figure 66.1.** The service has about 200 milliseconds to choose one of four actions, but half of all takeovers take more than 2.0 days to be reported and half of all scams more than 8.2 days. Until a report arrives, a fraud that was allowed looks like any honest payment. Source: lab ch66_fraud_problem, `python -m labs.ch66_fraud_problem.problem_lab`, default seed.

*Costs.* A missed fraud costs its amount. A block that is wrong costs more than a check. Policies are compared by total cost, not by how much fraud they catch.

**Friction cost.** The price an honest customer or agent pays when a transaction is held: an agent's time, a delayed payment, a customer who stops trusting the service.

*Who is checked.* A check stops a takeover because the real owner answers the call. It rarely stops a scam, because the victim is the one paying and will usually confirm. Scams need an action aimed at the victim: a warning and a short delay.

*Labels.* Fraud is known only when it is reported, takeovers within a few days, scams often after a week or two. Recent transactions are not yet labelled, which every later chapter must respect.

**Label delay.** The time between a fraud and its report, which is when the transaction can first be labelled as fraud: about two days for takeovers and eight for scams in the lab.

*Takeaway.* Choose an action before the money moves, compare policies by total cost, aim the check at the person who can stop the fraud, and treat recent transactions as unlabelled.

## 66.4 Worked example: A SIM-swap check saves about 7.2 million of 31.3 million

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

## 66.5 Trade-offs in practice: Fraud caught, friction, action strength and label delay

- *Catching fraud or bothering customers.* Every action has a price on both sides. Check more payments when checks are cheap and fraud is costly; choose fewer checks when friction drives honest customers away.
- *Soft or hard actions.* A warning costs little and stops some scams; a block stops everything and costs the most when wrong. Block a large transfer with strong signs of fraud; choose a warning when the signs are weak.
- *Speed or information.* More data improves the decision but must arrive within the payment's time budget.
- *Waiting for labels.* Training on recent data catches new tricks but includes unreported fraud labelled as honest.

## 66.6 Common mistakes: Four ways to frame a fraud problem badly

- *Starting with the model.* Without actions and costs there is no way to choose a threshold.
- *Counting fraud caught, not cost.* A policy can catch more and cost more.
- *One action for every fraud.* Checks do little against scams.
- *Ignoring report delay.* Recent fraud looks honest.

## 66.7 The lab: Describe the network and price four policies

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

## 66.8 Exercises and review questions: Recall the framing, price a policy, extend the lab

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

## 66.9 Design record: A decision record for the fraud problem

Table 66.3 keeps one choice for each kind of fraud, because the SIM-swap check saves 7.2 million and still leaves scams almost untouched. To write your own (template in Appendix A), start from your losses by kind of fraud and what a check costs you.

**Table 66.3.** Decision record for the fraud problem

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Action against takeovers | Check when the SIM was swapped in the last 24 hours or the device is new | 1,413 honest transactions checked, total cost 24,172,400 against 31,344,500 for allowing everything (from the lab) | Criminals stop needing a SIM swap |
| Action against scams | Warn and delay transfers to new recipients over three times the sender's usual amount | Total cost 22,915,320 at 200 a check, cheaper than any lab policy (from the answer-key extensions) | The share of scams in losses changes |
| Check price | Check every new recipient only below 311 shillings a check | At 500 a check it bothers 37,036 honest customers and costs 38,327,830 (from the lab and the answer-key extensions) | The true cost of a check is measured |
| Success measure | Total cost, not fraud caught | Blocking over 200,000 stops 7.6 million of fraud and still costs 27,980,100 (from the lab) | Costs or actions change |
| Labels | Treat recent transactions as unlabelled until their reports arrive | Of 37 scam transactions in the 7 days before day 30, 7 had been reported by day 30 (from the answer-key extensions) | The report delay shortens |

## 66.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* A real service has more actions than four: step-up checks by short message service (SMS), a call from an agent, a limit on the daily total, a hold for review by an analyst. Each has its own price and its own delay. Fraud rules and models are reviewed by risk and compliance staff, and a regulator may ask why a customer's payment was blocked, so record the reason for every action. Keep a rule-based policy running beside any model so that the service still works when the model is down ([Chapter 74](ch:74)). Label delay never ends: chargebacks, customer complaints and agent reports keep arriving for weeks.

*Review checklist.*

- Is the decision stated: when, how fast and with which actions?
- Does each mistake have a price, including friction?
- Is each type of fraud matched to an action that can stop it?
- Is the label delay measured for each type?
- Are success measures set before any model is chosen?
- Is the reason for each action recorded?

*Failure stories.* The lab's policy that checks every new recipient stops the most fraud and still costs 38,327,830 against 31,344,500 for doing nothing (from the lab, default seed).

*Last checked.* December 2026. The authors, title, venue and year of the cited paper were checked; its text was not reread, so check any page before quoting it.

*Further reading.* D. Sculley and others, "Hidden Technical Debt in Machine Learning Systems", NIPS 2015. [Chapter 44](ch:44) covers the stages of an ML system and Chapter 74 covers fallbacks.

## 66.11 Summary: Frame the problem as a decision with actions and costs, compare by cost and wait for labels

- State the problem as a decision with a time budget, actions and costs.
- Compare policies by total cost; match the action to the fraud.
- Know when labels arrive before you train on them.

Further reading: Chip Huyen, *Designing Machine Learning Systems*, O'Reilly, 2022, chapter 2 (framing ML problems). D. Sculley and others, "Hidden Technical Debt in Machine Learning Systems", NIPS 2015.
