---
title: "The training pipeline"
description: "Nobody can say which model was running. Record, reproduce and promote with checks, then test it in a lab you run yourself."
chapter: 71
part: 7
needs: [67, 68, 69, 70]
read_minutes: 60
lab_minutes: 60
updated: 2026-12-23
---

*Needs: Chapters [67](ch:67) to [70](ch:70). You will meet: runs log, model registry, promotion check. Time: about 1 hour to read, 1 hour for the lab.*

![An investigator in a headscarf stands at the open doors of a tall cupboard filled with boxes of one shape and rests a hand on one of them, coloured orange. A man from the team stands on the other side with a hand to his head, unable to help.](../images/ch71-opening.svg)

**Opening picture.** The boxes stand for models. One was running on the day of the fraud, but they all look alike and nobody wrote down which.

## 71.1 The problem: Nobody can say which model was running

Three months after launch, an investigator asks why the model let a fraud through, and the team cannot say which model was running. A notebook trained it on someone's laptop; the data has since been refreshed; retraining gives a different model. A training pipeline fixes this by making every model a recorded function of its inputs, and by letting a model into production only through a registry that checks it. What must be written down so that anyone can rebuild that model and show why it was allowed in?

## 71.2 Learning goals: Record, reproduce and promote with checks

By the end of this chapter you will be able to:

- list what a training run depends on and record a hash of each;
- show when two runs give the same model, and find what silently changes it;
- keep an append-only log of runs and their results;
- promote models through a registry with automatic checks, and roll back;
- explain why one run's score is not enough to promote a model.

## 71.3 Core ideas: Recorded inputs, a runs log, a registry and promotion checks

*A run is a function of its inputs.* The model depends on the config (loss, epochs, learning rate), the training data, the code, and the random seed. Fix all four and the weights come out the same, bit for bit; change any one and they may not. Record a hash of each, and a hash of the weights, so two runs can be compared at a glance.

*Data includes its order.* Stochastic gradient descent visits rows in a shuffled order that starts from the order it is given. A query without an ORDER BY can return the same rows in a different order and give a different model. Hash the rows in the order training sees them.

Figure 71.1 follows four runs from their hashed inputs to the registry, which two of them never reach.

![Data, code, and the config with its seed are each recorded by hash and feed one training run, which produces a model with a hash of its own. Every run adds a line to an append-only runs log. The model then goes through the promotion checks on calibration and PR-AUC. One that passes enters the model registry as the next version: version 1 is run 9 and version 2 is run 12. One that fails is not promoted, as with runs 10 and 11. Four of the log's lines read: run 9, PR-AUC 0.5579, expects 52.6 of 54 frauds; run 10, PR-AUC 0.4954, expects 245.6 of 54 frauds; run 11, PR-AUC 0.5637, expects 33.6 of 54 frauds; run 12, PR-AUC 0.5702, expects 46.5 of 54 frauds.](../images/ch71-figure-71-1.svg)

**Figure 71.1.** Every input is recorded, and only a model that passes the checks is promoted to the registry. The hashes shown are the first eight characters of those of run 9. Source: lab ch71_fraud_pipeline, `python -m labs.ch71_fraud_pipeline.pipeline_lab`, default seed.

**Runs log.** An append-only file in which every run adds one record: its inputs' hashes, its weights' hash and its validation results.

**Model registry.** The short list of runs allowed into production, each with a version number; promotion and rollback add to its history and never erase it.

**Promotion check.** An automatic test a challenger must pass before it enters the registry. A challenger must pass checks on matured labels ([Chapter 68](ch:68)): calibration within a band, slices no worse ([Chapter 70](ch:70)), and a ranking gain larger than chance. The last one is the hardest: one run's score includes luck from the seed.

*Takeaway.* Record the data, code, config and seed of every run, keep an append-only log and a registry, and promote a challenger only when it passes checks on more than one run.

## 71.4 Worked example: The seed alone moves PR-AUC by 0.06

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

## 71.5 Trade-offs in practice: Exact or statistical, snapshot or query, automatic or human, strict or loose

- *Bit-for-bit or statistically reproducible.* Fixed seeds and single-threaded training give identical weights; parallel training on GPUs often cannot, so record the spread instead. Even the language version matters: Python 3.12 made sum() of floats more exact, so the same code trained different weights on 3.11 and on 3.13. The shared model code now adds floats in a plain loop, which gives the same weights on both. Record the environment with the run. Ask for bit-for-bit identity when it is cheap (one thread and a fixed seed); choose the recorded spread when training is parallel.
- *Snapshot or query.* Copying the training data costs storage; re-running a query is cheap but returns whatever the tables hold today.
- *Automatic or human promotion.* Checks catch the known failures; a person signs off the change that reaches customers. Add a person when a release touches customers directly; choose automatic promotion for low-risk retraining that passed every check.
- *Strict or loose margin.* A strict margin rejects real gains; a loose one promotes luck. Judge on several seeds or with a confidence interval ([Chapter 73](ch:73)).

## 71.6 Common mistakes: Five ways to lose track of a model

- *Training from a notebook.* Nothing records what went in.
- *Unordered data.* The same rows in a new order make a new model.
- *Promoting on one run.* The winner may only have the luckier seed.
- *Validating on immature labels.* Recent frauds are not reported yet, so every model seems to expect too many frauds and the check says nothing about which model is good.
- *Overwriting the registry.* Without history there is nothing to roll back to.

## 71.7 The lab: A pipeline with a registry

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

![Six bars from zero give the PR-AUC of the same model, data and code under seeds 0 to 5: 0.5579, 0.4960, 0.5297, 0.5150, 0.5337, 0.4987. Seed 0 is marked. The highest and the lowest are 0.06 apart.](../images/ch71-figure-71-2.svg)

**Figure 71.2.** Seed 0 gives PR-AUC 0.5579 and seeds 1 to 5 give 0.4960 to 0.5337, so one seed is one draw. Nothing but the seed changed between the bars. Source: lab ch71_fraud_pipeline, `python -m labs.ch71_fraud_pipeline.pipeline_lab`, default seed.

*When your result differs.* The seeds, data order and registry rules are fixed, so Table 71.2 must match exactly. If the hashes differ, check that the rows are in the default order and that the shared model code adds floats in a plain loop; if only the last row differs, check `--margin` and `--label-day`.

*Limits of the lab.* The registry is a file on one machine, the model is a small logistic regression and only 54 frauds stand behind each check. The lab has no scheduler, no model server and no person signing off a release.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can name the four things a run depends on.
- [ ] I can say why sorting the rows changed the model.
- [ ] I can say why version 2 should not have been promoted.

## 71.8 Exercises and review questions: Recall the record, measure the spread, extend the lab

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

## 71.9 Design record: A decision record for the release process

A promotion margin of 0.01 looks strict until the seeds are run: the same model scores anywhere from 0.4960 to 0.5712. Table 71.3 therefore asks for several seeds. Measure the spread of your own model first, then set the margin in your copy of the Appendix A template.

**Table 71.3.** Decision record for the release process

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Recorded inputs | Hash the config, the data in order, the code and the seed; log every run append-only | Sorting the rows changed the data hash and moved PR-AUC from 0.5579 to 0.5638 (from the lab) | A new input, such as the environment, can change a model |
| Promotion margin | 0.01, judged on several seeds and not on one run | Seeds 0 to 19 span PR-AUC 0.4960 to 0.5712, and 2 of the 19 other seeds beat seed 0 by the margin (from the answer-key extensions) | The spread of seeds is re-measured |
| Calibration check | Expected frauds within reach of those labelled, on matured labels | The weighted run expected 245.6 of 54 and was rejected; with labels known by day 38 only 20 frauds were labelled and all four runs were rejected (from the lab) | Labels mature faster or slower ([Chapter 68](ch:68)) |
| Registry | Append-only history; rollback moves the current pointer | After a rollback the history reads 1, 2, 1, with 13 runs logged (from the lab) | Promotion needs a human sign-off |

## 71.10 Notes for practitioners: What production adds to this chapter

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

*Further reading.* D. Sculley and others, "Hidden Technical Debt in Machine Learning Systems", NIPS 2015, pages 2503 to 2511. Eric Breck, Shanqing Cai, Eric Nielsen, Michael Salib and D. Sculley, "The ML Test Score: A Rubric for ML Production Readiness and Technical Debt Reduction", IEEE Big Data 2017. [Chapter 73](ch:73) gives the confidence intervals that the promotion margin needs.

## 71.11 Summary: Record every input, promote through checks and judge on more than one run

- Record a hash of the config, data (in order), code and seed for every run, and log runs append-only.
- Promote through a registry with checks on matured labels, and keep the history for rollback.
- Judge challengers on several seeds or with confidence intervals; one run is partly luck.
