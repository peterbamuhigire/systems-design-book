---
title: "Dataset and ETL"
description: "A model that looks excellent offline and fails in production. Build features and labels as they were known at the time, then test it in a lab."
chapter: 68
part: 7
needs: [10, 66, 67]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: Chapters [10](ch:10), [66](ch:66) and [67](ch:67). You will meet: point-in-time feature, target leakage, maturity window. Time: about 1.5 hours to read, 1 hour for the lab.*

![A man stands behind a table covered with rows of joined paper records. He holds up one page of a darker shade, taken from a gap in the rows. Its mark is at the end of the row of small boxes; on every other page the mark is near the start.](../images/ch68-opening.svg)

**Opening picture.** He lifts out the one page written after the day it describes. A training set may hold only what was known that day.

## 68.1 The problem: A model that looks excellent offline and fails in production

The data team extracts sixty days of transactions, joins on customer and complaint tables, labels every transaction reported as fraud, and hands over a training set. The model trained on it looks excellent. In production it is worse than the old rules.

This chapter measures two causes. Some feature used information that did not exist when the transaction happened (leakage), and some labels were wrong because fraud had not been reported yet when the data was taken (label delay). What was known at the moment of each decision, and does the training set show only that?

## 68.2 Learning goals: Build features and labels as they were known at the time

By the end of this chapter you will be able to:

- compute features point-in-time, from what was known at the transaction;
- recognise target leakage through fields updated after the event;
- measure how a leak inflates offline results and hurts production;
- build labels as known on the training day, and leave immature labels out;
- choose how long a maturity window to use.

## 68.3 Core ideas: Point-in-time features, target leakage and a maturity window

**Point-in-time feature.** A feature computed for one transaction from only the events timestamped before it. Joining against a table as it is today (an account status, a complaint log, a customer's median over all their history) brings the future into the past.

In Figure 68.1 one feature is read from two places, and only the later one can see the complaint.

![The feature asks whether the account filed a complaint within 7 days. On a day scale from 10 to 30, a transaction happens at noon on day 20 and the account's complaint is filed on day 23. In training data built point in time, and in production on day 20, the feature looks at days 13 to 20 and reads 0. In an extract taken on day 60 it looks forward at days 20 to 27, takes in the complaint and reads 1. That forward window is marked as the leak.](../images/ch68-figure-68-1.svg)

**Figure 68.1.** A feature may look back from its transaction but never forward. The extract taken on day 60 reads 1 because it saw a complaint filed three days after the payment. Source: sections 68.3 and 68.4.

**Target leakage.** A feature that carries the answer because the fraud itself changed it: a complaint, a frozen account, a refund. Such fields make offline metrics excellent and production poor, and a model that relied on them can do worse than one that never saw them.

*Late labels.* On the day the data is taken, much of the fraud from the last week or two is still unreported and labelled honest. Training on it teaches the model that recent fraud patterns are honest.

**Maturity window.** The number of most recent days left out of training, about as long as the typical report delay, so that the labels kept are nearly final; it removes most wrong labels at the cost of fewer rows.

*Takeaway.* Compute every feature only from events before the transaction, distrust fields that the fraud itself changes, and leave the newest days out of training.

## 68.4 Worked example: A complaint feature reads 0 on day 20 in production and 1 in the extract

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

## 68.5 Trade-offs in practice: Fresh labels, rich features, snapshots and leak fixes

- *Fresh or mature labels.* Recent data catches new tricks; mature labels are correct. A maturity window trades one for the other. Choose a short window when fraud tricks change fast; choose a long window when reports arrive slowly and wrong labels hurt more.
- *Rich or safe features.* Fields from other systems are tempting; each needs a timestamp to be joined point-in-time. Use a field when it carries a reliable event time; choose to leave it out when its time is the date of the extract.
- *Batch or event log.* Snapshots of current tables leak; an append-only event history makes point-in-time joins possible.
- *Fixing leaks.* Removing a leaky feature lowers the offline number to what production will show.

## 68.6 Common mistakes: Four ways to build a training set that lies

- *Joining current tables.* Account status today is not account status at the transaction.
- *Whole-history aggregates.* A customer's median over all time includes the future.
- *Labelling with today's knowledge only.* Recent fraud is labelled honest.
- *Celebrating a jump in offline metrics.* Check first what the new feature looks at.

## 68.7 The lab: A leak and late labels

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

The leak promised a jump from 0.559 to 0.638 and delivered a fall to 0.431. A fifth of the training frauds were labelled honest on the snapshot day; leaving out the immature fortnight removes all of them. PR-AUC hardly moves, from 0.535 to 0.536: about half the training rows go too, and on 103 test frauds a small gain could not be told from luck ([Chapter 73](ch:73)).

*When your result differs.* The network and the reports use a fixed seed, so Table 68.2 must match exactly. If it differs, check that you left `--snapshot-day` and `--maturity-days` at their defaults; only the last row changes them.

*Limits of the lab.* The leaky feature is built on purpose and the report delays are generated, so real leaks are subtler and harder to find. The lab has no real extract jobs, no joins across systems and no clock skew.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say why the leaky model does worse than the honest one in production.
- [ ] I can say which frauds are most often unreported on day 30, and why.
- [ ] I can choose a maturity window from the report delays in [Chapter 66](ch:66).

## 68.8 Exercises and review questions: Recall the rules, count the unlabelled, extend the lab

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

## 68.9 Design record: A decision record for the training set

With 48 of 243 frauds still labelled honest on day 30, Table 68.3 leaves the newest 14 days out of training. Measure your own report delay before you write that row in the Appendix A template.

**Table 68.3.** Decision record for the training set

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Feature timing | Compute every feature from events before its transaction | The leaky complaint feature reported PR-AUC 0.638 offline and gave 0.431 in production, against 0.559 point-in-time (from the lab) | A new feature is added |
| Whole-history aggregates | Use a median up to the transaction, not over the extract | The whole-extract median gave offline 0.527 and 0.521 on production's features, a milder leak (from the answer-key extensions) | The event history is rebuilt |
| Label cut | Label as known on the snapshot day and drop immature days | On day 30, 48 of 243 training frauds were labelled honest and PR-AUC fell to 0.535 (from the lab) | The report delay changes |
| Maturity window | 14 days | Leaving out 7, 14 and 21 days gives PR-AUC 0.475, 0.536 and 0.489 on 80,640, 55,791 and 31,244 rows (from the answer-key extensions) | Report delays are re-measured ([Chapter 66](ch:66)) |
| Snapshot day | Record it with every dataset | On day 45, 40 of 346 frauds were unreported; a 14-day gap leaves none (from the answer-key extensions) | Retraining runs more often |

## 68.10 Notes for practitioners: What production adds to this chapter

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

*Further reading.* Shachar Kaufman, Saharon Rosset and Claudia Perlich, "Leakage in Data Mining: Formulation, Detection, and Avoidance", KDD 2011. [Chapter 66](ch:66) measures the report delays and [Chapter 72](ch:72) builds the same features at serving time.

## 68.11 Summary: Compute features point-in-time, suspect fields the fraud changes and leave out immature labels

- Compute every feature from events before its transaction; keep an event history so you can.
- Suspect any field that changes because of the fraud.
- Label as of the snapshot, and leave out days whose labels have not matured.

Further reading: Shachar Kaufman, Saharon Rosset and Claudia Perlich, "Leakage in Data Mining: Formulation, Detection, and Avoidance", KDD 2011.
