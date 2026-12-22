---
title: "Features and training-serving skew"
description: "A model can be wrong in production while nothing crashes. Find skew, price it and refuse to serve a mismatch, then test it in a lab you run yourself."
chapter: 72
part: 7
needs: [66, 67, 68, 69, 70, 71]
read_minutes: 60
lab_minutes: 60
updated: 2026-12-22
---

*Needs: Chapters [66](ch:66) to [71](ch:71). You will meet: training-serving skew, feature registry. Time: about 1 hour to read, 1 hour for the lab.*

![Two kitchens stand side by side with a wall between them, and the same recipe sheet hangs in both. A man measures salt with a big spoon; a woman in the other kitchen measures it with a tiny one.](../images/ch72-opening.svg)

**Opening picture.** Same recipe, two spoons, and no alarm sounds. The kitchens stand for two programs that work out the same number in two different ways.

## 72.1 The problem: A model can be wrong in production while nothing crashes

The model was trained on features computed in batch from history. In production, a separate service computes the same features one transaction at a time, written by another team from a description in a ticket. If the two disagree, the model receives inputs it never saw in training, and nothing crashes: the scores are simply wrong. This chapter makes the disagreement visible and builds the guards against it. The question: how do you know the service computes each feature the way training did, and what does a mismatch cost?

## 72.2 Learning goals: Find skew, price it and refuse to serve a mismatch

By the end of this chapter you will be able to:

- describe a feature by its definition, window, owner and version in a registry;
- find training-serving skew by comparing served values with a batch recomputation;
- measure what a skew costs when the threshold was chosen on clean features;
- explain why a skew that touches few transactions can cost the most;
- refuse to serve a model whose feature versions do not match.

## 72.3 Core ideas: Feature definitions, skew, why ranking metrics miss it and one checked definition

*A feature is a definition, not a column.* "Sender's transactions in the last 24 hours" fixes the window, the clock and what counts. "Transactions today" is a different feature with the same column name.

**Feature registry.** The record of each feature's definition, window, version and owner; the model records which versions it was trained on.

**Training-serving skew.** Any difference between the values a model learned from and the values it is served. Common causes: two code paths (batch SQL and online code), different windows, a different statistic (mean for median), time zones, defaults for missing values, and stale copies of reference data.

This is drawn in Figure 72.1.

![An example. Past payments go from the history store through the training code, which counts the sender's transactions in the last 24 hours and gets 4. A live payment goes from a phone through the serving code, which counts since midnight and gets 1. A time line between them shows the same 4 earlier transactions and the two windows. The two values do not match: that is a training-serving skew.](../images/ch72-figure-72-1.svg)

**Figure 72.1.** Training and serving must compute each feature from the same definition, or the model sees different inputs. Here the same four payments count as 4 in training and 1 in serving. The payments on the time line are an example. Source: section 72.3.

*Why ranking metrics miss it.* Skew often shifts many scores a little in the same direction, which barely changes their order, so PR-AUC hardly moves. But the threshold was chosen on clean scores, so the number of alerts and the frauds caught change. And a skew can land exactly on the transactions that matter: new accounts, night transfers, first payments.

*One definition, checked.* The cure is to compute each feature with one piece of code for both training (replayed point in time) and serving, or to log served features and train on the logs. The guard is a skew check: recompute a sample of served features offline and alert on any mismatch.

*Takeaway.* Define each feature once, compare a sample of served values with the offline ones, and judge skew by what it costs at the threshold, since PR-AUC will hardly show it.

## 72.4 Worked example: The stale copy touches 1.5% of transactions and costs four times as much as no skew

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

## 72.5 Trade-offs in practice: Shared code or logs, exact or approximate, fresh or cached, sample size

- *Shared code or logged features.* Shared code keeps definitions identical but ties batch and online systems to one language. Logging the served features is exact, but the history begins only on the day logging starts. Choose shared code when both systems can run one language; choose logging when they cannot, and accept the wait for history.
- *Exact or approximate features.* Online systems may approximate (a sketch for distinct counts); then train on the same approximation. Choose approximate counts, and train on them, when exact counts are too slow online; choose exact when the data is small enough.
- *Freshness of reference data.* A copy is fast and cheap; a live lookup is fresh but adds latency ([Chapter 74](ch:74)).
- *Check size and tolerance.* A larger sample finds rare mismatches; deterministic features should have zero tolerance.

## 72.6 Common mistakes: Five ways to let two implementations drift apart

- *Two implementations from one description.* They will differ somewhere.
- *Judging skew by PR-AUC.* Check the feature values and the alert counts.
- *A tolerance for deterministic features.* Any mismatch is a bug.
- *Silent defaults.* A missing value replaced by a typical one hides the very cases that are new.
- *Changing a definition in place.* Give it a new version and retrain.

## 72.7 The lab: A serving service with four mistakes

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
                signup = -900  # not in the launch-day copy: the default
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

The same run is charted in Figure 72.2, with one bar for each serving mistake; a bar's length is the total cost on days 30 to 44, in shillings.

![Six bars from zero give the total cost of the same model and threshold under each serving mistake: no skew 234,800, night hours read in UTC 219,400, count since midnight 280,300, mean, not median, amount 398,900, stale copy of account ages 985,300, all four together 1,141,000 shillings. A dashed line marks the cost with no skew. The stale copy and all four together are marked as the costliest.](../images/ch72-figure-72-2.svg)

**Figure 72.2.** No skew costs 234,800; the stale copy costs 985,300 and all four together 1,141,000. Compare each bar with the dashed line, which marks the cost with no skew. Source: lab ch72_fraud_features, `python -m labs.ch72_fraud_features.feature_lab`, default seed.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say why PR-AUC rose with two of the mistakes while the cost rose too.
- [ ] I can say why the stale copy hurts scams more than takeovers.
- [ ] I can say what tolerance a skew check should use for these features.

## 72.8 Exercises and review questions: Recall the skew, price a mistake, extend the lab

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

## 72.9 Design record: A decision record for feature serving

The artefact here is a decision record (template in Appendix A). Table 72.3 fills one from the lab results and the answer-key extensions.

**Table 72.3.** Decision record for feature serving

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Feature definition | One definition per feature, with a name, version, owner and window, computed by the same code for training and serving | The mean in place of the median differed on 99.7% of transactions and raised the cost from 234,800 to 398,900 (from the lab) | A feature can only be approximated online, so training must use the same approximation |
| Skew check | Recompute a sample of served features offline; zero tolerance for deterministic features | A 2% tolerance passed the stale copy that cost 985,300; checking every 1,000th transaction found nothing (from the lab and the answer-key extensions) | A feature is statistical and cannot match exactly |
| Reference data | Refresh the copy often, or look it up live and pay the latency ([Chapter 74](ch:74)) | The stale copy changed 838 transactions, and 11 of the 103 frauds were among them (from the lab) | The latency budget cannot afford a live lookup |
| Version pin | The model records its feature versions and is refused when they differ | The registry deployed the model with matching versions and refused it after sender\_24h became version 2 (from the lab) | A definition must change: give it a new version and retrain |

Now do the same for your own system.

## 72.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Real systems add a feature store, streaming jobs that compute counts as events arrive, and a backfill job that rebuilds history when a definition changes. Each is one more place where the training and serving values can part. Log the features a model was served, with their versions, so that a doubtful score can be recomputed later. Watch the distribution of each served feature against its training distribution as a second line of defence, for features that cannot be matched exactly.

*Review checklist.*

- Does every feature have one definition, a version and an owner in a registry?
- Is each feature computed by the same code for training and for serving, or are served values logged and used for training?
- Does a skew check recompute a sample of served features offline, with zero tolerance for deterministic ones?
- Is the sample large enough to contain the rare cases, such as new accounts?
- Does the model record its feature versions, and does the service refuse a mismatch?
- Is reference data refreshed, or looked up, often enough?

*Failure stories.* In the lab, a copy of the sign-up table taken at launch changed only 1.5% of transactions, yet it cost 985,300 against 234,800 with no skew (from the lab, default seed). The newest accounts are where mule activity concentrates. A 2% tolerance on the skew check let it through. Source: the lab, not an outside incident.

*Further reading.* Martin Zinkevich, "Rules of Machine Learning: Best Practices for ML Engineering", Google, rules 29 to 37 (training-serving skew). Eric Breck and others, "The ML Test Score" ([Chapter 71](ch:71)), the tests on data and features.

*Last checked.* December 2026. Rules 29 to 37 of the Google guide were checked: they are its section on training-serving skew. For the ML Test Score paper, the authors, title and year were checked.

## 72.11 Summary: Define each feature once, check what is served and judge skew by cost

- Give each feature one definition, a version and an owner, and compute it with the same code for training and serving.
- Check served features against a batch recomputation, with zero tolerance for deterministic features.
- Judge skew by feature values and alert counts, not by PR-AUC.
