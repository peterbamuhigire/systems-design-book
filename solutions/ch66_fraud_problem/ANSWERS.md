# Chapter 66 answer key: Defining the fraud problem

## Lab steps

- **Step 2.** The synthetic network has 214,932 transactions in 60 days, of which 489 (0.23%) are fraud: 204 takeover transactions worth 9,056,800 shillings, reported after a median of 2.0 days, and 285 scam transactions worth 22,287,700, reported after a median of 8.2 days. Allowing everything loses 31,344,500. Blocking every transfer over 200,000 stops 7.6 million of fraud but refuses 1,398 honest transactions (total cost 27,980,100). Holding every transfer to a new recipient for a check stops the most fraud (fraud lost 19,809,830) but bothers 37,036 honest customers, so it costs more than doing nothing (38,327,830). Checking only when the SIM was swapped in the last 24 hours or the device is new bothers 1,413 and costs 24,172,400, the best of the four, yet it barely touches scams: a scam victim usually passes the check, because the victim is the one paying (the lab assumes a check stops 30% of scams).
- **Step 3.** With `--friction 200 --block-over 100000`: blocking over 100,000 stops more fraud (lost 14,983,300) but refuses 6,960 honest transactions and costs 35,863,300; at 200 a check, verifying new recipients (27,217,030) now beats doing nothing, and the swap-or-device check costs 23,748,500.

## Recall

1. A decision for each transaction, made before the money moves, within the payment's time budget: allow, hold for a check, warn and delay, or block.
2. A missed fraud costs its amount (and trust); a wrongly held honest transaction costs friction: a call, a delay, a customer who stops using the service. The two costs set where to act.
3. Fraud is confirmed only when it is reported, days or weeks later; scams especially. Labels for recent transactions are incomplete.

## Apply

4. The cost is 25,000,000 + 2,000 × 300 = 25,000,000 + 600,000 = 25,600,000. That beats allowing everything (31,344,500) by 5,744,500, so the policy pays.

## Extend the lab

5. Measured with `python -m solutions.ch66_fraud_problem.extensions`: verifying every new recipient pays only if a check costs under 311 shillings per honest customer.
6. Measured: warning and delaying transfers to new recipients over three times the sender's usual amount (assuming half of scam victims stop and a fifth of takeovers are stopped) leaves fraud losses of 22,097,720, bothers 4,088 honest customers and costs 22,915,320 in all at 200 each, cheaper than any policy in the lab. Scams need an action aimed at the victim, not at an impostor.
7. Measured: of the 22 takeover and 37 scam transactions in the 7 days before day 30, 15 and 7 were reported by day 30; of the 43 and 73 in the 14 days before, 36 and 32. A model trained on day 30 sees most recent scams labelled as honest.

## Diagnose

8. Labels arrive late: half of all scams take more than 8.2 days to be reported. Of the 37 scam transactions in the 7 days before day 30 only 7 had been reported by day 30, and of 73 in the 14 days before, 32 (exercise 7). Recent scams look honest, so the count is too low. Judge a policy on periods old enough to be labelled, or wait for the report delay.

## Interview question

9. Start from the decision: at payment time, within about 200 ms, choose allow, step-up check, warn and delay, or block, for each transfer, cash-out and payment. Define the costs of a missed fraud (its amount, plus reputational loss) and of a false alarm (friction, by action), the fraud types and how each is detected and reported, the label delay, and the success measures: fraud loss per million shillings moved, share of honest customers bothered, and decision latency. Then build data and labels (Chapter 68), a baseline (Chapter 70) and a model, and roll out behind a fallback (Chapter 74).

## Write your own

10. A good answer contains: (a) the decision and the moment it is taken; (b) for each policy, the loss left plus the friction, each with its count; (c) when a loss becomes known, since the newest sales cannot be judged yet.

    Sample: a shop makes 200 credit sales a month of about 15,000 shillings each, and 12 are never paid. No check costs 12 × 15,000 = 180,000. A call to a guarantor costs 500 of the clerk's time and stops three bad sales in four. Calling for all 200 leaves 3 × 15,000 + 188 × 500 = 139,000. Calling only for the 40 new customers, who make 8 of the 12 bad sales, stops 6 and costs 6 × 15,000 + 32 × 500 = 106,000. Choose that one. A sale counts as unpaid only 30 days later.

    The common mistake is to pick the policy that stops the most loss and leave out what the check costs honest customers.
