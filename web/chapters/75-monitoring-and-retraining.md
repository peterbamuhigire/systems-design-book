---
title: "Monitoring and retraining"
description: "A model can lose recall while every dashboard stays green. Choose signals, read delayed labels and retrain with care, then test it in a lab."
chapter: 75
part: 7
needs: [66, 67, 68, 69, 70, 71, 72, 73, 74]
read_minutes: 60
lab_minutes: 60
updated: 2026-12-23
---

*Needs: Chapters [66](ch:66) to [74](ch:74). You will meet: population stability index, label maturity. Time: about 1 hour to read, 1 hour for the lab.*

![A guard stands beside the closed front gate of a compound and looks away to the left. Behind him, on the right, a man with a bag walks in along a new path through a gap in the hedge.](../images/ch75-opening.svg)

**Opening picture.** The guard stands for the fraud check. The gate is quiet, so all seems well, but a new path goes round it and nobody watches.

## 75.1 The problem: A model can lose recall while every dashboard stays green

The model went live on day 30 and worked. On day 45 the takeover gangs changed their habits. Instead of moving the money within hours of the subscriber identity module (SIM) swap, they wait between half a day and two days. Often the swap is no longer "in the last 24 hours" when the money moves. Nothing breaks, no error is logged, and the dashboards stay green. Which signal would have shown the change, how soon, and would retraining have fixed it?

## 75.2 Learning goals: Choose signals, read delayed labels and retrain with care

By the end of this chapter you will be able to:

- compute the population stability index (PSI) for inputs and scores;
- explain why input drift can miss a change in a rare class and alarm on a harmless one;
- measure performance as labels arrive, and say how mature each figure is;
- compare retraining policies on the same days;
- recognise when a feature, not more data, is what is missing.

## 75.3 Core ideas: Drift scores, delayed labels, retraining and the feature that changed meaning

**Population stability index.** A score of how far the share of values in each bin today has moved from the share at training time (PSI); above 0.2 is commonly read as a large shift.

*Drift monitoring.* PSI needs no labels, so it is available at once. But fraud is two transactions in a thousand: a change in how fraudsters behave hardly moves any input distribution, while ordinary changes in honest behaviour can move them a lot.

*Performance monitoring with delayed labels.* Recall and losses are what matter, and they need labels, which arrive days or weeks later. A recall figure for last week uses only the frauds reported so far, which are the quickly reported kinds.

**Label maturity.** The share of a period's frauds that have been reported so far; show each recall figure with it and revise the figure as labels arrive.

Figure 75.1 sets the early signal above the late one. Days run across; the upper chart gives the score's daily PSI (no unit) and the lower one recall in %.

![Two charts share a scale of days 30 to 60. The upper one shows the daily drift of the score, known the same day: it never passes 0.068, far below the 0.2 that is commonly read as a large shift. The lower one shows recall for each 5-day window of transactions, counting only the frauds reported within 3 days of its end: 95% for days 30 to 34, when 20 of 39 frauds were reported, 100% for days 35 to 39, when 12 of 24 frauds were reported, 100% for days 40 to 44, when 21 of 40 frauds were reported, 58% for days 45 to 49, when 26 of 52 frauds were reported, 62% for days 50 to 54, when 32 of 46 frauds were reported, 32% for days 55 to 59, when 31 of 45 frauds were reported. A dotted line marks day 45, when the gangs changed their habits.](../images/ch75-figure-75-1.svg)

**Figure 75.1.** Score drift is known the same day but stays quiet after the gangs change; recall falls, and is known only after labels arrive. Each recall bar counts only the frauds reported by the day shown, so it is an early figure; Table 75.1 gives the final ones. Source: lab ch75_fraud_monitoring, `python -m labs.ch75_fraud_monitoring.monitor_lab`, default seed.

*Retraining.* Retraining on recent data lets the model learn new patterns, but only patterns its features can express and only once examples have been reported. Waiting for labels to mature makes training data complete but old; using fresh labels makes it current but incomplete.

*Which feature changed meaning.* When performance falls for one kind of fraud, ask what that kind now looks like. Here swap\_24h stopped describing takeovers; a 72-hour version does.

*Takeaway.* Treat a drift score as a question and not an answer, show every recall figure with its label maturity, and when one kind of fraud slips, ask which feature stopped describing it.

## 75.4 Worked example: Recall fell from 97% to 38% while no input drifted for that reason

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

## 75.5 Trade-offs in practice: Drift alarms, label freshness, retraining schedule, retrain or redesign

- *Drift alarms.* Cheap and immediate, but they alarm on harmless changes and miss rare-class changes; use them to investigate, not to page someone. Choose this when you need a cheap early look at inputs; do not choose it to catch a change in a rare class.
- *Fresh or mature labels.* Fresh labels show new patterns sooner; mature labels are complete. The best choice depends on how fast fraud changes and how late it is reported. Choose fresh labels when fraud changes faster than reports arrive; choose mature labels when reports arrive quickly and patterns are stable.
- *Scheduled or triggered retraining.* A schedule is predictable; triggers react faster but need trustworthy signals.
- *Retrain or redesign.* More data cannot teach a model a pattern its features cannot express.

## 75.6 Common mistakes: Five ways to read a green dashboard as a healthy model

- *Treating no drift as no problem.* A rare class can change without moving any input.
- *Paging on PSI.* Alarms on harmless drift teach people to ignore alarms.
- *Reporting immature recall as final.* Show how many labels each figure rests on.
- *Retraining on mature labels only* when the world is changing fast.
- *Retraining blindly.* Check the retrained model like any new version (Chapters [71](ch:71) and [74](ch:74)).

## 75.7 The lab: Three ways to watch the model

*Goal.* Watch version 1 on days 30 to 59 by input drift and by delayed recall, and compare three retraining policies on days 45 to 59.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch75_fraud_monitoring/monitor_lab.py`. Version 1 is trained on days 0 to 29 and uses the threshold 0.030 from [Chapter 67](ch:67). PSI uses ten bins from the training days' deciles. Retraining every 5 days uses all days so far with the labels reported so far; the new feature swap\_72h is true when the SIM was swapped in the 72 hours before.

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

The only drift alarm is about a harmless change; recall, even read early, shows the real one. Retraining helps a little; the new feature helps more, once the new pattern is in the training data. Yet one retraining on day 45, without the new feature, cost least of all: 1,174,800. On 15 days of fraud such gaps may be luck, so compare policies over a longer period, with intervals ([Chapter 73](ch:73)).

*When your result differs.* The data and models use fixed seeds, so Table 75.2 must match exactly. If it differs, check that Chapter 67's threshold of 0.030 is unchanged; if only the last row differs, check `--alarm 0.1 --lag 7 --every 15`.

*Limits of the lab.* The change on day 45 is built into the generated data, and one takeover pattern stands for all the ways fraud can shift. Real systems have several changes at once, noisier labels and people who review alerts.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say why new\_recipient drifts and why it does not matter.
- [ ] I can say why the early recall figures differ from the final ones.
- [ ] I can say why swap\_72h failed when the model was retrained only on day 45.

## 75.8 Exercises and review questions: Recall the signals, read a window, extend the lab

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

## 75.9 Design record: A decision record for monitoring and retraining

Retraining only on mature labels cost 1,835,800, more than never retraining at all (1,492,300), so Table 75.3 accepts fresh labels that are incomplete. Where reports arrive within hours the choice may differ: write your own reporting delay beside that row (template in Appendix A).

**Table 75.3.** Decision record for monitoring and retraining

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Drift alarms | Use PSI to start an investigation, never to page someone | At 0.2 the only alarm was new\_recipient on 4 days, a harmless change; at 0.1 it fired on 29 of 30 days (from the lab) | A drift measure is shown to track loss for this model |
| Performance report | Recall by fraud kind, shown with its label maturity | Recall known after 3 days read 58%, 62% and 32% against final 75%, 67% and 38% (from the lab) | The reporting delay changes |
| Retraining | Retrain on fresh labels through the registry and a shadow check | Keeping version 1 cost 1,492,300; retraining once, on day 45, cost 1,174,800; retraining every 5 days cost 1,446,500; retraining only on mature labels cost 1,835,800 (from the lab and the answer-key extensions) | Fraud changes faster or slower than reports arrive |
| Feature fix | When one kind of fraud slips, look for the feature that changed meaning | Retraining with swap\_72h cost 1,216,700 and caught 41 of 70 takeovers against 29 (from the lab) | The new pattern is not yet in the training data |

## 75.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Real systems add a case-management tool whose reviewers' decisions become labels at once, customer reports that arrive weeks later, and chargebacks that settle months later; each has its own delay and bias. Keep a sample of transactions that the model would have blocked but were allowed, if the product can bear it, so that recall can be measured without waiting. Record every retraining run in the runs log and promote the new version only through the promotion check ([Chapter 71](ch:71)).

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

## 75.11 Summary: Drift scores start questions, recall by kind answers them and a new feature fixes what data cannot

- Drift monitoring is cheap and fast but blind to rare-class change; use it to investigate.
- Monitor outcomes by fraud kind, with label maturity shown, and the frauds customers report that the model missed.
- Retrain on fresh labels through the registry and shadow checks; when one kind of fraud slips, look for the feature that changed meaning.
