---
title: "Running a live system"
description: "The payment API fails at 2 a.m. and nobody knows who is in charge. Set a target, write the steps, run the response, learn after, then test it in a lab."
chapter: 83
part: 8
needs: [8, 11, 64]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 8](ch:8) (a trace shows where a request spent its time), [Chapter 11](ch:11) (a fault-tolerant system plans for failure) and [Chapter 64](ch:64) (a monitor raises an alert when a reading crosses a line). You will meet: service-level objective, runbook, incident commander, post-incident review, rollback, schema migration, change management. Time: about 1.5 hours to read, 1 hour for the lab.*

![A server room at night, with a moon in the window and a clock at two. Six worried engineers in everyday clothes crowd round one orange machine. Five reach for its front and top at once, the sixth holds its cable, and nobody is looking at anyone else.](../images/ch83-opening.svg)

**Opening picture.** Six engineers, one failing machine, and nobody in charge. Some of them press its buttons at the same moment, and nobody notices.

## 83.1 The problem: The payment API fails at 2 a.m. and nobody knows who is in charge

A mobile-money company runs a payment API. At two in the morning a bad release makes one request in three fail. An alert wakes six engineers. All six start looking at logs, two restart servers at the same time, nobody tells the support desk, and the fault lasts almost two hours. The code was not the main problem. The team had no agreed target, no written steps and no named lead. What should be ready before the next bad release, and who should do what when the alert fires?

## 83.2 Learning goals: Set a target, write the steps, run the response, learn after

By the end of this chapter you will be able to:

- set a service-level objective and work out the error budget it leaves;
- write an alert that fires on what users feel, not on every cause;
- write a runbook that another person can follow at 3 a.m.;
- run an incident with named roles and write a review that blames no one;
- plan a rollback and a safe schema migration, and manage a change with the people it affects.

## 83.3 Core ideas: A target, a checklist, a named lead and a note afterwards

Think of a hospital ward round. There is a standard checklist, one named lead, and a note written afterwards so that the next shift learns from this one. A live system needs the same three things, and a target that says how much failure is too much.

**Service-level objective.** A target for how well a service must work, stated as a share of good minutes or good requests over a period, such as 99.5% of requests succeed each month. The share that may fail is the error budget from [Chapter 74](ch:74): 0.5% here. While budget remains, the team may ship changes. When it runs out, reliability work comes first.

An alert should fire on a symptom a user feels, such as the error rate, and not on a cause such as high CPU. Many causes never hurt a user, and a new cause will not be on the list. Figure 83.1 puts a response in order and gives each role its own lane.

![Time runs from left to right in five numbered steps across four lanes, one for each role. 1, an alert fires on a symptom users feel. 2, an incident commander is named. 3, the roles are split: a communicator, a scribe and a fixer. 4, during the incident the commander decides what is tried next, the communicator updates the status page, the scribe writes the timeline and the fixer follows the runbook and rolls back if needed. 5, after recovery all four join a review that blames no one.](../images/ch83-figure-83-1.svg)

**Figure 83.1.** A named lead, a communicator, a scribe and a fixer stop everyone fixing and nobody talking. Read down the fourth step to see four people busy with four different jobs. Source: section 83.3.

**Runbook.** A written list of steps for one known kind of failure, in the order to do them, short enough to follow when tired. Each step says what to check or do, so that the person on call does not have to think of it under pressure.

**Status page.** A page, kept apart from the system it reports on, where users read what is broken, since when and when the next update will come. The communicator writes it, so that users do not flood the support line. If it ran on the failed system it would fail with it.

**Incident commander.** The one person who runs an incident: who decides what is tried next, who tells the users, and when it is over. The commander does not fix the fault; a fixer does that by following the runbook. Two other roles help: a communicator who keeps users and colleagues informed, and a scribe who writes the timeline as it happens.

**Post-incident review.** A written account, made after recovery, of what happened, in time order, what made it worse or better and what will change, each change with an owner and a date. It describes the system and the steps, not a guilty person. A review that names a culprit teaches people to hide the next fault.

**Rollback.** Putting the previous working version back in place of the new one. It is the fastest fix for a bad release, so it should be practised and planned before it is needed.

**Schema migration.** A change to the shape of a database, such as a new column, made while the system is running. A safe one goes in small steps so that old and new code both work at every step: add the new column, write to both, copy the old data across, read from the new column, and only then drop the old one.

**Change management.** Telling the people a change touches, agreeing when it happens, and having a way back. It is what turns a change in a company from a surprise into a plan. A conversion from an old system to a new one needs it most, whether the strategy is to switch on one day, to run both for a while or to move a group at a time.

*Takeaway.* Set a target as a share of good requests, alert on what users feel, name one commander, follow the runbook, roll back fast, and write a review that blames the system, not a person.

## 83.4 Worked example: How much failure does 99.5% allow?

The payment API promises that 99.5% of minutes are good each month. Work out the budget.

1. *Count the minutes.* A 30-day month has 30 × 24 × 60 = 43,200 minutes.
2. *Find the share that may fail.* 100 minus 99.5 is 0.5%.
3. *Multiply.* 43,200 × 0.005 = 216 minutes. That is the error budget: about three and a half hours a month.
4. *Compare other targets.* Table 83.1 shows what each target leaves.

**Table 83.1.** Error budget for each availability target over a 30-day month

| Target | Share that may fail | Budget in minutes |
| --- | --- | --- |
| 99.0% | 1% | 432 |
| 99.5% | 0.5% | 216 |
| 99.9% | 0.1% | 43 |
| 99.99% | 0.01% | 4 |

5. *Read the cost.* Each extra nine cuts the budget to a tenth, and the work and cost of meeting it rise faster than that. Choose the target the users need, not the highest one.

The 99.5% is a value chosen for this example, not a standard.

*Try it with.* A service promises 99.0% over a 30-day month. Use Table 83.1 to say its budget in minutes, then say how many 108-minute incidents it can absorb before the budget is gone.

## 83.5 Trade-offs in practice: Every safeguard costs attention or speed

- *A tight target or a loose one.* A tight target leaves little budget and slows releases. A loose one lets users suffer before anyone acts. Choose a tight target when users lose money or safety for each bad minute; choose a loose target when a short outage costs little.
- *Alert on symptoms or on causes.* Symptom alerts are few, and each one means a user is affected. Cause alerts catch some faults earlier and wake people for faults that do no harm. Alert on the symptom when a person is paged at night; add a cause alert only for a fault that is certain to reach users later.
- *A short alert window or a long one.* A short window finds a fault sooner and fires on noise. A long window is calm and slow.
- *Rollback or fix forward.* Rolling back is fast and safe when the old version still works. A fix forward is needed when the data has already changed shape.
- *Big-bang or phased conversion.* Switching everyone at once is quick and risks everyone. A phased move costs longer and risks one group at a time.

## 83.6 Common mistakes: Five ways a live system hurts the people running it

- *No target.* Without a number, every failure is an argument about whether it matters.
- *Alerts on everything.* People stop reading them, and the one that matters is missed.
- *A runbook nobody has run.* It is out of date on the day it is needed.
- *Everyone fixing, nobody leading.* Two people make opposite changes and nobody tells the users.
- *A review that finds a person.* The lesson is lost, and the next fault is hidden.

## 83.7 The lab: Run a simulated incident with a runbook and write the review

*Goal.* Work out an error budget, watch a planted fault burn it, follow a runbook to recover and check a review for its required parts.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch83_operations/operations.py`; run it from the repository root with `python -m labs.ch83_operations.operations`. It simulates the minutes in memory, makes no network call and prints the same output for the same seed.

*Options.* `--slo 99.5` and `--days 30` set the target and the window (defaults 99.5 and 30). `--skip 3` leaves out one runbook step, numbered 1 to 5 (default 0, none). `--minutes 130` sets the length of the simulation and `--seed 7` the seed (defaults 130 and 7).

*Steps.*

1. Run the command above and read the budget, the alert minute and the minute service is restored.
2. Run it with `--slo 99.9` and see how the same incident uses a larger share of a smaller budget.
3. Run it with `--skip 3` and read what happens when the rollback step is left out.
4. Answer the exercises, then write a runbook for a failure of your own.

*Results to expect (from the lab).*

```text
error budget (99.5% over 30 days): 216 minutes
fault at minute 10; alert at minute 12; restored at minute 118
bad minutes: 108; budget used: 50%
minute  20: budget used 5%
minute  40: budget used 14%
minute  60: budget used 23%
minute  80: budget used 32%
minute 100: budget used 42%
minute 120: budget used 50%
runbook in order restores: True | one step skipped restores: False
review problems: none
```

Table 83.2 shows the budget draining while the fault lasts.

**Table 83.2.** Error budget used during the simulated incident

| Minute | Budget used |
| --- | --- |
| 20 | 5% |
| 40 | 14% |
| 60 | 23% |
| 80 | 32% |
| 100 | 42% |
| 120 | 50% |

The fault starts at minute 10 and the alert fires at minute 12, after two bad minutes in a row. The five runbook steps in order take 106 minutes, so service is restored at minute 118 and the incident uses 108 bad minutes, half the month's budget, in two hours. With `--skip 3` the rollback never happens and nothing restores service. The run ends with 120 bad minutes and 56% of the budget used, and the loss goes on. At a 99.9% target the budget is only 43 minutes: the default run uses 251% of it, and the run without a rollback uses 279%. The simulation proves the arithmetic and the ordering. It does not show how fast a real team would act.

*When your result differs.* The simulation is seeded, so the lines must match exactly. If they differ, check that you used the default `--seed 7`, `--minutes 130` and `--slo 99.5`; if only the restore minute differs, check that `--skip` is 0.

*Limits of the lab.* The minutes are simulated in memory with fixed step times. A real incident has unclear symptoms, slow handovers and steps that fail.

## 83.8 Exercises and review questions: Recall the terms, run the lab, change the target

The answers are under Chapter 83 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is an error budget, and what happens when it is used up?
2. Why should an alert fire on the error rate and not on CPU? Write the first line of a runbook for that alert, so that another person can follow it at 3 a.m.
3. What are the incident commander's job and the one thing the commander does not do?

*Apply*

4. A service promises 99.9% over 30 days. How many minutes of failure does it allow?
5. A team adds a new column, then drops the old column on the same day, in one step. What can go wrong, and what order is safe?

*Extend the lab*

6. Run `python -m labs.ch83_operations.operations --slo 99.9`. What share of the budget does the same incident use now?
7. Run it with `--skip 3`. Does service recover, and why?
8. Run it with `--minutes 60`. What does the output show, and what is missing from it?

*Diagnose*

9. A team alerts when CPU is above 80%, sees no alert during an outage in which checkout returns errors, and calls the service healthy. Find the error.

*Interview question*

10. "A release breaks checkout at midnight. Walk me through the first thirty minutes."

*Write your own*

11. Choose a failure that really happens where you work: the till, the water pump, the power. Set a monthly target and work out its budget in minutes. Write a runbook of at most five steps, then watch a colleague follow it without your help.

## 83.9 Design record: A runbook and review for the system you design

Table 83.3 is for whoever is woken at two in the morning: a runbook for one failure, with the review that follows it (template in Appendix A). Step 3 is the one that cannot be skipped. Left out of the lab, the service is still down when the run ends.

**Table 83.3.** Runbook and post-incident review for the payment API

| Part | Entry | Check |
| --- | --- | --- |
| Symptom | Error rate above 2% for two minutes | Alert rule in the lab |
| Step 1 | Acknowledge the page and name an incident commander | Commander named by minute 18 |
| Step 2 | Check the latest deploy and the error graph | Deploy time compared to fault time |
| Step 3 | Roll back the latest deploy | Error rate begins to fall |
| Step 4 | Restart the payment workers | Workers healthy |
| Step 5 | Confirm the error rate is back to normal | Rate below 2% |
| Review | Timeline, cause, roles and one action with an owner and a date | Review check in the lab |

The 2% line and the times come from this example. Set your own line just above the error rate you see on a normal day, and time each step in a drill.

## 83.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Real objectives are measured over a rolling window and often watched by how fast the budget burns, so a fast burn pages a person and a slow burn opens a ticket. A runbook lives beside the alert that points to it and is tested by a drill. A large organisation rotates the commander role and keeps a status page for users. Rollback of a database change is harder than rollback of code, which is why the small steps of a safe migration matter. Costs deserve a ceiling too: a spend limit that cuts the service off when it is reached trades a surprise bill for an outage, so the limit should degrade the service instead.

*Review checklist.*

- Is there a stated objective and a computed budget?
- Does each alert fire on a symptom, and does it link to a runbook?
- Has someone who did not write the runbook followed it?
- Is the commander named at the start of every incident?
- Does each review end in actions with owners and dates?
- Is every release reversible, and has the rollback been tried?
- Is each schema change split into steps that old and new code survive?

*Failure stories.* In the lab, skipping the rollback step leaves the fault in place: 56% of the budget is gone when the run ends and service is still down.

*Further reading.* Beyer and others on service-level objectives and error budgets in site reliability engineering; Dennis and others on conversion strategies and change management; and Rawat and Pathak on spend ceilings that degrade a service.

## 83.11 Summary: Set the target, write the steps, name the lead, learn after

- Set a service-level objective and work out the budget it leaves.
- Alert on the symptom a user feels.
- Write the runbook, and run it before the night you need it.
- Name one incident commander, and write a review that blames no one.
- Make every release reversible, and change a schema in small steps.
