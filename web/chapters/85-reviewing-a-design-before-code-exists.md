---
title: "Reviewing a design before code exists"
description: "The design looks fine to everyone and still has four holes. Review with a card, run a walkthrough, mark decisions, track debt, then test it in a lab."
chapter: 85
part: 8
needs: [77, 78, 84]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-22
---

*Needs: [Chapter 77](ch:77) (an assumption is written down so it can be tested), [Chapter 78](ch:78) (a decision records its alternatives, and a non-goal is stated) and [Chapter 84](ch:84) (a plan names what was not covered). You will meet: design review, review card, walkthrough, firm decision, technical debt, debt register. Time: about 1.5 hours to read, 1 hour for the lab.*

![A designer points proudly at a large page on the wall. It shows a chain of twelve steps from a small school building to a phone, but four of the steps are torn holes. Three colleagues, two standing and one seated, look at it and smile.](../images/ch85-opening.svg)

**Opening picture.** All three reviewers like the page and nobody mentions the holes. A design can have four of them and still look finished.

## 85.1 The problem: The design looks fine to everyone and still has four holes

A school asks for a service that sends fee reminders by short message service (SMS). The designer writes a one-page design: a nightly job, one SMS gateway, done. Three colleagues read it and say it looks good. Two months after launch, the bursar asks why parents who use a foreign number get nothing, why nobody planned for a gateway outage, and whether parents can reply. The design never said. The question this chapter answers is: how do you review a design so that the gaps are found before anyone writes code?

## 85.2 Learning goals: Review with a card, run a walkthrough, mark decisions, track debt

By the end of this chapter you will be able to:

- review a design with a fixed card of questions, so that a gap shows as a no or an unknown;
- run a walkthrough with four named roles, so that the talk stays on the design and off its author;
- mark each decision as provisional or firm, and say what would make it firm;
- write each shortcut taken on purpose into a debt register with a cost and a trigger;
- compare a review with a list of planted gaps and score it.

## 85.3 Core ideas: Ask the same questions of every design, in a room with four roles

Think of a building inspector. The inspector does not wander round and say it looks fine. The inspector walks a checklist: wiring, exits, load, drainage. A design needs the same treatment, because a reader who only skims sees what is there and misses what is not.

**Design review.** A planned reading of a design by people other than its author, before any code is written, to find gaps while they are still cheap to fix. The review is of the design, not of the person.

**Review card.** A fixed list of questions asked of every design, each answered yes, no or unknown. A no or an unknown is a gap to close. Table 85.1 gives the card used in this chapter.

**Table 85.1.** The design review card: ten questions with a yes, no or unknown

| Question | Gap it finds | Answer |
| --- | --- | --- |
| Is the decision stated in one sentence? | A design that cannot be summarised | Yes, no or unknown |
| Is at least one alternative written down? | No alternative | Yes, no or unknown |
| Is every assumption the design relies on listed? | Undeclared assumption | Yes, no or unknown |
| Is at least one non-goal written down? | No non-goal | Yes, no or unknown |
| Is there a plan for when a part fails? | No failure plan | Yes, no or unknown |
| Is each decision marked provisional or firm? | Unmarked decision | Yes, no or unknown |
| Does each need trace to a part of the design? | Orphan need | Yes, no or unknown |
| Are the threats and trust boundaries named? | Missing security view | Yes, no or unknown |
| Is each shortcut in the debt register? | Hidden debt | Yes, no or unknown |
| Can a new reader follow it in ten minutes? | Too dense | Yes, no or unknown |

The lab checks the first five rows by script. The other five need a person.

**Walkthrough.** A meeting in which the author presents a design step by step and the others look for gaps with the card. It has four roles, each held by a different person, drawn in Figure 85.1.

![Four people sit round a table with the design in the middle. Top left, the author explains the design step by step and does not defend it. Top right, the reader asks the questions on the ten-question card. Bottom left, the chair keeps the time and keeps the talk on the design. Bottom right, the scribe writes every gap down and does not fix it. An arrow leads from the scribe to the review record, which holds the gaps found, the four roles and the decisions.](../images/ch85-figure-85-1.svg)

**Figure 85.1.** Four named roles keep a review on the design and off the author. The arrow leaves from the scribe, because a gap that is not written down is soon lost. Source: section 85.3.

The author explains and does not defend. The reader works through the card and asks the questions. The scribe writes every gap down, so that nothing depends on memory. The chair keeps to the time and stops an argument that has left the design. If one person holds two roles, the review gets weaker: an author who is also the scribe records only the gaps that feel fair.

**Firm decision.** A choice the team has settled and will not reopen without a new fact. It is the other half of the provisional decision of [Chapter 78](ch:78). A decision stays provisional until the named fact is known, and then it becomes firm or is replaced. A review asks which decisions are still provisional and what would settle them.

**Technical debt.** A shortcut taken on purpose that makes the design cheaper today and dearer later. It is not a mistake: a mistake is unplanned, and a debt is chosen with the cost in view.

**Debt register.** A list of the shortcuts a team chose, each with its cost to repay and a trigger, the event that says it is now time to repay. A debt with no trigger is never repaid, because nothing tells anyone when.

*Takeaway.* Ask every design the same questions in a room with four roles, settle provisional decisions, and keep each shortcut in a debt register with a trigger to repay it.

## 85.4 Worked example: Four gaps in the school reminder service

The design says: send fee reminders from a nightly job through one SMS gateway. Walk it through the card. Items 1 to 4 are the gaps; item 5 passes the card and still needs a question.

1. *Alternative.* The design lists none. The bursar might prefer to send on request from a screen, or to use email. Add both as alternatives, with a sentence on why the nightly job wins.
2. *Assumption.* The design lists one: parents have a phone. It relies on a second without saying so: every number is a Ugandan mobile number. Foreign numbers fail silently. Write the second assumption down.
3. *Non-goal.* Nothing says whether parents can reply. Write down that two-way replies are not a goal.
4. *Failure plan.* Nothing says what happens when the gateway is down. Write that the job retries three times and then lists the failed numbers for the bursar. Until the retry is built, its absence stays in the debt register below.
5. *Decision status.* The nightly job is marked firm, so the card shows a yes. No fact supports that mark yet, so change it to provisional until the first month of delivery reports is in.

The review also meets two shortcuts. Table 85.2 puts them in a debt register, costliest first. Costs are scored from 1 to 10 for this example.

**Table 85.2.** A debt register with a cost and a trigger for each shortcut

| Shortcut | Cost to repay | Trigger |
| --- | --- | --- |
| Hard-coded sender name | 8 | A second school joins |
| No retry on a lost reminder | 3 | The first lost reminder is reported |

The cost scores are judgements for this example, not measurements.

*Steps to order the register.*

1. Read the cost to repay for each shortcut: 8 and 3.
2. Sort from the largest: the hard-coded sender name (8), then no retry (3).
3. Read each trigger and watch for it; the register is only useful if someone looks.

*Cost drill.* A review also prices the design. A rural video service is quoted \$40.48 a month, and every sum is right. The model is wrong: egress was priced on the 400 GB stored, not on the 3,000 GB watched, so the true bill is \$248.48 (Table D.3). Ask what each cost line grows with.

*Try it with.* A third shortcut is a manual list of parents' numbers, cost 5, trigger "the list passes 200 names". Place it in the register and say which shortcut is now listed last.

## 85.5 Trade-offs in practice: A review costs time and cannot find everything

- *Early or late.* An early review of a rough design finds big gaps and misses detail. A late review of a detailed design finds detail and costs more to act on. Review early when the design is still a sketch; choose a late review once the interfaces and data are written down.
- *A fixed card or open reading.* A card finds the gaps it lists and misses the rest. An open reading finds the unexpected and misses the familiar. A good review uses the card first and then reads freely.
- *Big meeting or small.* More readers find more gaps, up to a point. As a rule of thumb, past about six the talk spreads thin and the chair loses grip. Invite more readers, up to six, when the design touches several teams; choose a small review of two or three when one team owns the whole design.
- *Pay debt now or later.* Repaying at once costs time now. Waiting costs more if the trigger is missed. The trigger exists so that the choice is made on purpose.
- *Firm early or provisional long.* A firm decision lets others build. A provisional one keeps options open and leaves others unsure what to rely on.

## 85.6 Common mistakes: Five ways a review gives false comfort

- *Reviewing the person.* Comments on the author, not the design, end the honesty of the next review.
- *No card.* Readers see only what is on the page and never what is missing.
- *One person, two roles.* The author who also takes notes records only the kind comments.
- *Debt with no trigger.* The register becomes a list of things nobody will ever do.
- *A review with no record.* A gap that is spoken and not written is forgotten by Monday.

## 85.7 The lab: Find the gaps planted in a design

*Goal.* Run the review card over a flawed design with four planted gaps, confirm that a clean version has none, score a reader's card, and check the walkthrough roles, the debt register and the decision status.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch85_design_review/design_review.py`; run it from the repository root with `python -m labs.ch85_design_review.design_review`. It makes no network call and prints the same output on every run.

*Options.* `--card "no alternative;no non-goal"` scores a reader's card against the planted list, with gaps separated by semicolons. `--people "author=Asha,reader=Brian,scribe=Cathy,chair=Dan"` checks the walkthrough roles. `--status firm` checks a decision status, and `--trigger "second school joins"` checks a new debt row (an empty trigger is flagged).

*Steps.*

1. Run the command above and read the gaps found in the flawed design and in the clean one.
2. Run it with `--card "no alternative;no non-goal;slow database"` and read how many gaps were found, missed and wrongly raised.
3. Run it with `--people "author=Asha,reader=Asha,scribe=Cathy,chair=Dan"` and read the problem.
4. Answer the exercises, then review a design of your own with the card.

*Results to expect (from the lab).*

```text
flawed design gaps: no alternative, undeclared assumption, no non-goal, no failure plan
clean design gaps: none
a reader's card scores: {'found': 2, 'missed': 2, 'false_alarms': 1}
walkthrough: ok
debt, costliest first: ['hard-coded sender', 'no retry']
```

The planted gaps and the sample reader's result are set out in Table 85.3.

**Table 85.3.** Planted gaps and which the sample reader found

| Planted gap | Found by the reader |
| --- | --- |
| No alternative | Missed |
| Undeclared assumption | Missed |
| No non-goal | Found |
| No failure plan | Found |
| Slow database (not planted) | False alarm |

The reader found two of four gaps and raised one that was not there. The two missed gaps are the ones that need the most care: an absent alternative and an assumption nobody wrote down, both invisible on the page. The lab shows that a card finds planted gaps. It does not show that a real review would find every gap in a real design.

*When your result differs.* The lab has no random part, so the output must match exactly. If it differs, check that you ran it from the repository root with no options; if only the card line differs, check that the `--card` text has gaps separated by semicolons.

*Limits of the lab.* The gaps are planted and named in advance. A real design hides gaps that nobody has a name for.

## 85.8 Exercises and review questions: Recall the terms, find the gap, run the lab

The answers are under Chapter 85 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Name the four walkthrough roles and say what each does.
2. What is the difference between a provisional and a firm decision?
3. Why must a debt register row have a trigger?

*Apply*

4. A design says "use one database" and lists no alternative. Which card row does it fail, and what would you add?
5. A design relies on a stable mobile network but lists only "users have phones". Which gap is this, and where would you find it?

*Extend the lab*

6. Run `python -m labs.ch85_design_review.design_review --card "no alternative;undeclared assumption;no non-goal;no failure plan"`. What is the score?
7. Run it with `--people "author=Asha,reader=Brian,scribe=Asha,chair=Dan"`. What does the check report?
8. Run it with `--status maybe`. What does the lab do, and why?

*Diagnose*

9. After a walkthrough everyone agrees, so the team marks the fee-reminder gateway choice firm and names no fact that settled it. Find the error.

*Interview question*

10. "You are asked to review a design the night before it is built. What do you do in the time you have?"

*Write your own*

11. Ask a friend for a plan that has not started yet, such as a school trip or a new stock room. Put the ten questions of Table 85.1 to it, count the noes and unknowns, and enter one shortcut in a debt register with its trigger.

## 85.9 Design record: A completed review card and walkthrough record

The artefact here is a completed review card with a walkthrough record: the gaps found, who held each role and what was decided (template in Appendix A). Table 85.4 fills one for the school reminder service.

**Table 85.4.** Review record for the school reminder service

| Part | Entry | Check |
| --- | --- | --- |
| Design reviewed | SMS fee reminders, one page | Named in the record |
| Roles | Author Asha, reader Brian, scribe Cathy, chair Dan | Four different people |
| Gaps found | No alternative, undeclared assumption, no non-goal, no failure plan | Each closed or owned |
| Decisions | Nightly job provisional until the first month of reports | Each marked |
| Debt | Table 85.2 rows | Each has a cost and trigger |
| Not covered | Security view and ten-minute read | Listed, not hidden |

The names, the costs and the not-covered list are choices for this example, not rules from any standard.

## 85.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Real reviews are short and regular, not rare and long. Many teams review a design in writing first and meet only for the gaps that need talk. A card grows with each real failure: when a gap slips past, a row is added so that it is asked next time. Debt registers are read at planning meetings, and the trigger is checked then. A review record is kept with the design, so that a later reader sees what was asked and what was left open.

*Review checklist.*

- Is the design reviewed by someone other than the author, before code?
- Is the card the same for every design?
- Are the four roles held by four different people?
- Is every decision marked provisional or firm?
- Does every debt row have a cost and a trigger?
- Does the record list what the review did not cover?

*Failure stories.* In the lab, a one-page design that three readers call fine hides four gaps, and the sample reader's card finds only two of them (from the lab, not an outside incident).

*Further reading.* Petre and van der Hoek on how expert designers weigh alternatives and hold decisions open; the essays collected by Monson-Haefel for practitioners' views on design judgement; and Dennis and others on structured walkthroughs.

## 85.11 Summary: Use the card, split the roles, mark decisions, price the debt

- Review every design with the same card, before code exists.
- Give the four walkthrough roles to four people, and write every gap down.
- Mark each decision provisional or firm, and say what would settle it.
- Put each shortcut in a debt register with a cost and a trigger.
- Record what the review did not cover.
