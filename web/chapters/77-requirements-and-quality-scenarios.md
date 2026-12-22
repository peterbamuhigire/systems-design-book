---
title: "Requirements and quality scenarios"
description: "It must be fast cannot be built or tested. Name who is asked, write a testable requirement and test it, then test it in a lab you run yourself."
chapter: 77
part: 8
needs: [F2, F10, 2]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter F2](ch:F2) (the life of a system, from need to retirement), [Chapter F10](ch:F10) (percentiles and estimates) and [Chapter 2](ch:2) (latency and throughput). You will meet: stakeholder, functional requirement, non-functional requirement, fit criterion, acceptance criterion, assumption, quality scenario, business rule. Time: about 1.5 hours to read, 1 hour for the lab.*

![In a clinic waiting room a phone lies on the counter and shows only a ring of loading dots. A nurse looks down at it with a worried face. A developer beside her points at the same phone and smiles. Four patients wait on a bench behind them.](../images/ch77-opening.svg)

**Opening picture.** One screen, two verdicts. The nurse calls it slow, the developer calls it fast, and nobody has written down what fast means.

## 77.1 The problem: "It must be fast" cannot be built or tested

A clinic asks for an appointment service. The nurse says it must be fast. The developer builds it and tests it on an office network with one user, where every screen answers in 90 ms, and calls it done. On the first Monday, 40 people use it at once from a clinic with a 2G link, and the booking screen takes nearly two seconds. The nurse says it is not fast. The developer says it is. Neither is wrong, because nobody wrote down what "fast" meant, for whom, under what load, or how it would be measured. How could the wish have been written so that a test could pass or fail it?

## 77.2 Learning goals: Name who is asked, write a testable requirement and test it

By the end of this chapter you will be able to:

- name the stakeholders of a system and say what each wants;
- compare interview, observation and document analysis, and say why one method alone misses some requirements;
- write a functional requirement, and a quality requirement with a measure, a percentile, a unit and least, planned and best values;
- list the assumptions a requirement rests on, including language, connectivity and regulation;
- test a quality requirement against a simulated load and report pass or fail.

## 77.3 Core ideas: Stakeholders, requirement families and measurable quality

A **stakeholder** is a person or group who pays for, uses, runs, maintains or is bound by the system, or who is affected by it. The clinic's payer (the clinic owner) is not always its user (the nurse). The others are the patient who gets the reminder, the operator who keeps it running, the maintainer who changes it and the regulator who sets the rules for health records. Each wants something different, and the payer's wish for low cost can fight the user's wish for speed. Figure 77.1 maps the six people to ask.

![The clinic appointment service stands in the middle with three people on each side, each saying what they want. Left, from the top: the payer, the clinic owner, wants low cost; the user, the nurse, wants a fast screen; the patient wants the reminder to arrive. Right: the operator wants few night calls; the maintainer wants easy changes; the regulator wants health records protected. The payer and the user are marked as two different people whose wishes can conflict.](../images/ch77-figure-77-1.svg)

**Figure 77.1.** Each stakeholder wants something different, and the payer is not always the user. The payer and the user are marked because they are two people here, and their wishes can pull apart. Source: section 77.3.

Requirements come from three kinds of fieldwork. An *interview* asks people what they need; it finds the wishes people can say aloud. *Observation* watches people work; it finds what they do and never mention, such as the nurse who writes the booking on paper first because the screen is slow. *Document analysis* reads the forms, rules and reports already in use; it finds the fields and rules that must carry over. Use all three, because each finds what the others miss.

**Functional requirement.** A sentence that names one thing the system must do: "A nurse can book an appointment for a patient."

**Non-functional requirement.** A statement of how well the system must do it, within what limits: speed, availability, security, usability and the like. Many teams call these *quality requirements*, and this book does too. Table 77.1 lists the families to ask about, including the local-context family that is easiest to forget.

**Table 77.1.** Requirement families, including the local-context family

| Family | The question it asks | Example for the clinic |
| --- | --- | --- |
| Function | What must the system do? | Book, move and cancel an appointment |
| Performance | How quickly, for how many? | Booking screen answers within 800 ms for 40 users |
| Availability | When must it be up? | Up during clinic hours |
| Security and privacy | Who may see or change what? | Only clinic staff see patient names |
| Usability | Who must be able to use it, and how? | A nurse with no training books in three taps |
| Local context | Which language, connection and rules apply? | Luganda and English screens; a 2G link; health-record rules |

**Fit criterion.** The measurable part of a quality requirement: a measure, a percentile, a unit and the values that count as acceptable. It makes the requirement testable.

**Acceptance criterion.** The check that the customer agrees will show the requirement is met, for example "the lab run in section 77.7 reports a 95th percentile at or under the planned value".

**Assumption.** Something the requirement takes as true without having checked it, such as "40 users at once is the Monday peak". Write assumptions down with the requirement so that someone can later find out they were wrong.

**Quality scenario.** One concrete situation that tests a quality requirement: who does what, under which conditions, and what response is measured. "When 40 nurses book at once on a 2G link, the booking screen answers within 800 ms at the 95th percentile" is a quality scenario. It names the source of the request, the load, the system and the measure, and it can be tested. [Chapter F10](ch:F10) explains why the measure is a percentile and not an average: a few very slow bookings hide inside a good average.

**Business rule.** A statement of policy that the system must obey, given an ID and its values once: "BR-1: a patient may hold at most 2 future bookings." Requirements and tests point to BR-1 and never repeat the number, so a change is made in one place. Table 77.4 in section 77.9 shows a rule table.

*Why before what.* Ask what problem a request solves, and check that it can be solved, before writing its requirements. A mobile-money operator asks for fraud scoring on every transfer. Asked why, the team learns the goal is to cut losses from stolen subscriber identity module (SIM) cards. Asked whether it is feasible, they find 90 days of labelled fraud cases, too few to train a score. A simple rule, a daily limit on a new SIM (BR-3), meets the goal now, and scoring waits for data.

*Flows.* For each use case write three things. The *main flow* is the usual steps. The *alternative flows* are valid other routes, such as booking for a walk-in patient. The *exception flows* say what happens when a step fails, such as the short message service (SMS) gateway being down. Most missed requirements hide in the alternative and exception flows. Check size too: a use case that needs more than about ten steps is probably two, and one that is a single step is probably a field.

*Priority.* Rank each requirement by value and by difficulty. Build high value with low difficulty first, plan high value with high difficulty, and question low value at any difficulty. Treat a stakeholder who has said nothing as a risk, not as agreement: ask the quiet ones again before the design is fixed, because their needs arrive late and cost most then.

The habit that sharpens these statements is to push each quality to its extreme and ask what breaks. If the clinic grew to 400 users, or the link dropped to nothing, which statements would still hold? The ones that fail are the ones whose assumptions you must write down.

*Takeaway.* Ask every stakeholder, state each quality as a fit criterion inside a scenario, and write down the assumptions that fail when you push the quality to its extreme.

## 77.4 Worked example: Turning "fast" into numbers the clinic can check

The nurse says the booking screen must be fast. Ask: fast for what, measured how, for how many, and what is not good enough? Ask again until each blank has a number.

1. *Measure:* the time from pressing Book to seeing the confirmation, called response time.
2. *Percentile:* 95. Nineteen bookings in twenty must meet the value; the slowest twentieth may not. A single worst case would be too strict to build for.
3. *Unit:* milliseconds (ms).
4. *Load and link:* 40 users at once, each booking about every 10 seconds, on a 2G link. These are assumptions, taken from the nurse's description of Monday morning and to be confirmed by observation.
5. *Values:* the nurse says over 1,200 ms is unusable, 800 ms feels fine and 500 ms would delight. These become least 1,200, planned 800, best 500.

Table 77.2 puts the five answers into one statement.

**Table 77.2.** A quality statement with least, planned and best values

| Field | Value |
| --- | --- |
| Statement | The booking screen answers within the planned time at 40 users on a 2G link |
| Measure | Response time |
| Percentile | 95 |
| Unit | ms |
| Better | Lower |
| Least (worst acceptable) | 1,200 |
| Planned | 800 |
| Best | 500 |

The statement is now testable: run 40 simulated users, take the 95th percentile of their response times and compare it with 800. The lab does this, and the answer is below in section 77.7.

*Steps to check the result.*

1. Take the lab's good system: a simulated 95th percentile of 494 ms.
2. Compare it with the planned value, 800 ms: 494 is under 800, so the statement passes.
3. Subtract to find the room left: 800 − 494 = 306 ms.

*Try it with.* Two other runs of the same statement give 1,050 ms and 1,300 ms. Say whether each is a pass, a conversation or a failure against least 1,200, planned 800 and best 500.

## 77.5 Trade-offs in practice: Precision, cost and how many requirements

- *Precise or flexible.* A single number is easy to test and hard to renegotiate. Least, planned and best values give room: meeting the planned value is a pass, falling between planned and least is a conversation and doing worse than least is a failure. Choose three values when the number may need to be renegotiated with the payer; choose one number when a rule or a contract fixes it.
- *Many requirements or few.* Every quality statement costs a test and a design choice. Write fit criteria for the four or five qualities that decide whether the clinic succeeds, and leave the rest as short notes until they matter. Keep the list short when the team is small and each test costs a day; choose more when a failure would harm people or break a law.
- *Ask early or build early.* Fieldwork takes days and a mistake found at that stage costs a conversation. The same mistake found after launch costs a rebuild. Ask first, but stop when new interviews stop finding new needs.
- *Percentile choice.* The 95th percentile suits a screen that people use every few seconds. A payment that must never be slow may need the 99th; a report run once a day may need only the median.

## 77.6 Common mistakes: Five ways to write requirements that cannot be tested

- *An adjective in place of a number.* "Fast", "secure" and "easy" cannot fail a test. Replace each with a measure, a unit and values.
- *An average where a percentile belongs.* An average of 300 ms can hide one booking in twenty that takes four seconds. State the percentile.
- *Asking only the payer.* The person who signs the cheque is rarely the person who uses the screen. Map the stakeholders and ask each.
- *Forgetting the local context.* A screen that needs fast broadband, or reads only in English, fails where it is used. Ask about language, connection and rules.
- *Hiding assumptions.* "40 users" is a guess until someone counts. Write it as an assumption so that it can be checked.

## 77.7 The lab: Write the requirements and test them against a simulated load

*Goal.* Check a requirements table for untestable rows, then test the booking requirement against a simulated load that passes and a planted one that fails.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch77_requirements/requirements.py`; run it from the repository root with `python -m labs.ch77_requirements.requirements`. It reads the clinic table, reports every quality row that lacks a measure, percentile, unit, direction or values, and then runs a seeded queue simulation of the booking service. The service time, link delay and user behaviour are assumptions, not measurements.

*Options.* `--users 40` sets the number of simultaneous users (default 40), `--seed 1` the random seed (default 1) and `--planned 800` the planned 95th percentile (default 800). The two systems are otherwise fixed. The good system has 4 workers, a service time of 60 ms and a link delay of 300 ms. The planted bad system has 1 worker and a service time of 400 ms. Both carry 40 users who each book about every 10 seconds, for 4,000 requests with seed 1.

*Steps.*

1. Run the command above and read the first line. A table with every quality row complete reports "none".
2. Read the good-system line: the simulated 95th percentile against the planned 800 ms.
3. Read the bad-system line and note why the same requirement fails.
4. Answer the exercises, then write the requirements table for a system of your own.

*Results to expect (from the lab, seed 1).*

```text
requirement problems: none
good system: p95 494 ms against planned 800 ms -> PASS
bad system: p95 581304 ms against planned 800 ms -> FAIL
```

The good system passes with 306 ms to spare. The bad system's single slow worker takes 400 ms per booking while a booking arrives every 250 ms on average, so the queue grows without limit and the 95th percentile climbs far past the requirement. Figure 77.2 plots the same run, one row for each system. The axis is the 95th percentile response time in milliseconds, on a logarithmic scale; the dashed line marks the planned value and the dotted line the least value.

![A dot chart on a logarithmic axis of milliseconds from 10 to 1,000,000. A dashed line marks the planned value, 800 ms, and a dotted line the least acceptable value, 1,200 ms. The good system, 4 workers at 60 ms a booking, sits left of the line at 494 ms. The bad system, 1 worker at 400 ms a booking, sits far to the right at 581,304 ms.](../images/ch77-figure-77-2.svg)

**Figure 77.2.** At 40 users the good system meets the planned value and the bad one misses it by far. The axis is logarithmic: each step to the right is ten times longer. Source: section 77.7.

*When your result differs.* The simulation is seeded, so the three lines must match exactly. If they differ, check that you used `--users 40 --seed 1 --planned 800`; if only the bad system differs, check that it still has 1 worker and a 400 ms service time.

*Limits of the lab.* The simulated users book at steady random intervals on one fixed link delay. Real clinics have bursts, dropped connections and retries, so the 494 ms is a first estimate to confirm on the real network.

## 77.8 Exercises and review questions: Recall the families, test a statement, extend the lab

The answers are under Chapter 77 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Name the six kinds of stakeholder in Figure 77.1 and say what each wants.
2. What four parts of a quality requirement make up its fit criterion?
3. Why is a percentile a better measure of response time than an average?

*Apply*

4. "The screen must be fast" fails several checks in the lab's requirements checker. Which four fields does it lack?
5. A requirement gives least 1,200 ms, planned 800 ms and best 500 ms. A test measures a 95th percentile of 950 ms. Is that a pass, a conversation or a failure?

*Extend the lab*

6. Add a third quality row for the reminder SMS (the time from the booking to the SMS being sent, 99th percentile, in seconds) and check that the table still reports no problems.
7. Run `python -m labs.ch77_requirements.requirements --users 400`. Does it still pass? Say which assumption in section 77.4 you have just broken.

*Diagnose*

8. A requirement reads "the 95th percentile of booking time is at most 800 ms", and a test with 5 users on a quiet morning passes it. The team signs it off. Find the error.

*Interview question*

9. "A client tells you the new system must be user-friendly. What do you do next?"

*Write your own*

10. Take one complaint of "too slow" from your own school, shop or clinic. Write it as a quality requirement with a measure, percentile, unit, load and least, planned and best values. Then time 20 real cases and say whether it passes.

## 77.9 Design record: A requirements table for the clinic service

Before the clinic pays, it can check the service against Table 77.3, a requirements table (template in Appendix A). Q1 is settled for now by the lab's 494 ms. Q2 and A1 are still assumptions, and the last column says so.

**Table 77.3.** Requirements table for the clinic appointment service

| ID | Kind | Statement | Fit criterion | Evidence |
| --- | --- | --- | --- | --- |
| F1 | Functional | A nurse can book an appointment for a patient | Acceptance: the booking appears on the day's list | Fieldwork: observation |
| F2 | Functional | A patient gets an SMS reminder the day before | Acceptance: one SMS per booking, sent the day before | Fieldwork: interview |
| Q1 | Quality | The booking screen answers at 40 users on a 2G link | Response time, 95th percentile, ms; least 1,200, planned 800, best 500 | Lab: 494 ms (from the lab, seed 1) |
| Q2 | Quality | The service is up during clinic hours | Availability, %; least 98, planned 99.5, best 99.9 | Assumption: not measured |
| A1 | Assumption | 40 users at once is the Monday peak | To confirm by counting on a real Monday | Assumption |

**Table 77.4.** Business rules, each value defined once

| ID | Rule | Value | Used by |
| --- | --- | --- | --- |
| BR-1 | A patient may hold at most this many future bookings | 2 | F1 |
| BR-2 | The reminder SMS is sent this many hours before the visit | 24 | F2 |
| BR-3 | A new SIM may send at most this much mobile money per day (the fraud example in section 77.3) | 500,000 UGX | Fraud rule |

In your own table, change the values before the wording: take least, planned and best from the people who will use the screen, and name who will count the users.

## 77.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Requirements change. Keep the table under version control with a date and a name against each change, and agree who may change a planned value. Real load is bursty and the real link varies, so measure on the real network before you promise a number. Quality values often depend on each other: a lower response time can cost more servers, and a higher availability can cost more money than the clinic will pay, so show the price beside the value.

*Review checklist.*

- Does every stakeholder in the map have at least one requirement?
- Does every quality row have a measure, percentile, unit and three values?
- Is each number marked as measured or as an assumption?
- Are language, connectivity and regulation asked about?
- Can each requirement be failed by a test that someone could run?
- Is there an owner who may change each planned value?

*Failure stories.* In the lab, a clinic booking screen with a 60 ms service time passes at 4 workers. One worker with a 400 ms service time misses the limit by hundreds of times. The words "answers within 800 ms" decide the design only once they carry a load and a percentile.

*Last checked.* December 2026, for the publication details of the readings below. This chapter names no tool version or price.

*Further reading.* Alan Dennis, Barbara Haley Wixom and David Tegarden on the fieldwork methods behind requirements; Marian Petre and André van der Hoek on stretching each quality to its extreme; and Randy Stafford's essay on balancing stakeholders' interests with technical requirements, "Architecting Is About Balancing", in 97 Things Every Software Architect Should Know, edited by Richard Monson-Haefel.

## 77.11 Summary: A requirement is a number with a unit, a percentile and a test

- Ask every kind of stakeholder, and use interviews, observation and documents together.
- Write each quality requirement with a measure, a percentile, a unit and least, planned and best values.
- Write assumptions down, including language, connection and regulation.
- Test the requirement against a simulated load, and report pass or fail.
