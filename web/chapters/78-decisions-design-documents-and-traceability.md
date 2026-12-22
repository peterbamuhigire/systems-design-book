---
title: "Decisions, design documents and traceability"
description: "Nobody remembers why the queue was chosen. Record a decision, weigh options, trace a design and find the gaps, then test it in a lab you run yourself."
chapter: 78
part: 8
needs: [77]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 77](ch:77) (requirements with identifiers, so that a design can point to each one). You will meet: provisional decision, design document, non-goal, traceability, orphan, change impact, change intake. Time: about 1.5 hours to read, 1 hour for the lab.*

![In a store room a new developer lifts up a box and looks at it with a puzzled face. Every other box on the shelves has a label; this one has none. Beside her are a cleared desk and an empty chair.](../images/ch78-opening.svg)

**Opening picture.** The box stands for an old decision. It has no label, and the person who put it there has left. Is it safe to remove?

## 78.1 The problem: Nobody remembers why the queue was chosen

A school-fees team picks a managed queue to send short message service (SMS) receipts. A year later a new developer finds the bill, sees a cheaper option and proposes a change. Nobody remembers what else was considered, what the team assumed about volume or who agreed. The old developer has left. The new one reverses the choice, the receipts stop for two days and the school owner asks who decided. What should the team have written down on the day it chose, so that a stranger could check the choice and see which need it served?

## 78.2 Learning goals: Record a decision, weigh options, trace a design and find the gaps

By the end of this chapter you will be able to:

- write a decision record with a status, an owner, a revisit trigger and at least two options plus doing nothing;
- compare options with weights and run a sensitivity test to find out whether the choice would change;
- write a one-page design document with assumptions and non-goals;
- build a traceability table from need to requirement to design to test, and find the orphans;
- choose the diagram that answers a given question.

## 78.3 Core ideas: Status, options, traceability and the right diagram

A **decision record** ([Chapter F2](ch:F2)) holds the choice, the options rejected and the reason. Table 78.1 fills one in for a choice much like the receipts queue: how a clinic sends its SMS reminders. Three fields do most of the work: the status, the owner and the revisit trigger.

**Provisional decision.** A choice the team acts on while knowing it may change, because some fact is not yet known. A decision has one of three statuses. *Open* means no choice has been made. *Provisional* means a choice has been made and a named event will reopen it. *Firm* means the choice stands until a change request says otherwise. Most early choices are provisional, and saying so is honest: it tells the next reader which choices are safe to build on.

**Table 78.1.** One decision record, filled in

| Field | Entry |
| --- | --- |
| Title | Use a managed queue for SMS reminders |
| Status | Provisional |
| Owner | Clinic IT lead |
| Revisit when | Monthly volume passes 40,000 messages |
| Context | Reminders must survive a restart of the booking service |
| Options | Managed queue; own broker; database table; do nothing |
| Decision | Managed queue |
| Assumptions | Monthly volume stays under 50,000 messages |
| Consequences | A monthly bill; one more service to watch |

Always list *do nothing* among the options. It is the baseline: the cost of the problem if no one acts. If the best option is only slightly better than doing nothing, the effort may not be worth it.

**Design document.** A short document, ideally one page, that says what will be built, why, which assumptions it rests on and what it will not do. It is written before the code so that a reader can disagree while changing the design is cheap.

**Non-goal.** A thing the design chooses not to do, written down so that nobody expects it. "The queue does not retry across a provider outage longer than one hour" is a non-goal. It protects the team from a promise it never made.

Options are compared with weights. Give each criterion a weight, score each option from 1 to 5 against each criterion and take the weighted average. The result is a number, but the weights are opinions. A **sensitivity test** moves each weight a little and checks whether the winner changes. If a small move flips the winner, the choice is a close call, and the decision record should say so.

**Traceability.** The ability to follow each need to the requirement that states it, the design item that meets it and the test that checks it, and to follow the chain back again. It is kept as a table with one row per link.

**Orphan.** An item with a missing link: a requirement with no test, a test with no requirement, or a design item with no need. A requirement with no test cannot be shown to be met. A test with no requirement checks something nobody asked for. A design item with no need is cost with no purpose. Figure 78.1 has one or more of each kind.

**Change impact.** The set of design items and tests that must be revisited when a need or requirement changes, found by following the traceability links from the changed item.

**Change intake.** The step that sorts each incoming request before anyone estimates it. A *change request* alters something already agreed: a requirement, a decision or a promised date. It needs the impact set and a named approver. An *enhancement* adds a new need; it joins the requirements list with a new ID and is ranked by value and difficulty ([Chapter 77](ch:77)). *Maintenance* restores agreed behaviour that broke, such as a bug or an expired certificate; it needs a test and no new requirement. Sorting first matters because each kind has a different owner and a different cost: a team that treats an enhancement as maintenance adds scope without anyone deciding to.

![Three rows joined by upward arrows. Top: needs N1 and N2. Middle: requirements R1, R2 and R3, with dashed empty places for R9 and R7, which do not exist. Bottom: design items D1 to D3 and tests T1 to T3. R1 traces to N1; R2 and R3 trace to N2. D1 and T1 trace to R1, and T2 to R2. The orphans are hatched: R3 has no test, T3 points to the missing R7, D2 points to the missing R9 and D3 points to nothing.](../images/ch78-figure-78-1.svg)

**Figure 78.1.** An orphan is a gap: a requirement with no test, a test with no requirement or a design item with no need. Follow the arrows upward, and any hatched box is a question to answer before release. Source: section 78.7.

Last, choose the diagram by the question. Table 78.2 lists the common ones. A diagram that does not answer a question the reader has is decoration.

**Table 78.2.** Which diagram answers which question

| Question | Diagram | What it shows |
| --- | --- | --- |
| Who uses the system and from where? | Context diagram | The system as one box with its users and neighbours |
| What happens, in what order? | Sequence diagram | Messages between parts over time |
| Where does the data go? | Data-flow diagram | Data stores, processes and flows |
| What states can a record be in? | State diagram | States and the events that move between them |
| What stores what? | Entity-relationship diagram | Tables or entities and their links |
| Which role may create, read, update or delete which data? | Create-read-update-delete matrix | A grid that exposes gaps and overlaps |

*Takeaway.* Give each decision a status, an owner and a revisit trigger, list do nothing among the options, test the weights, and trace every need to a test so that orphans show.

## 78.4 Worked example: Scoring three ways to send SMS reminders

The team scores three options on cost, risk and skills, each from 1 (worst) to 5 (best). A higher score is better, so a cheap option scores high on cost. The weights are 0.3 for cost, 0.5 for risk and 0.2 for skills, because a lost reminder is the worst outcome.

1. Managed queue: 0.3 × 3 + 0.5 × 5 + 0.2 × 4 = 0.9 + 2.5 + 0.8 = 4.2.
2. Own broker: 0.3 × 2 + 0.5 × 2 + 0.2 × 2 = 0.6 + 1.0 + 0.4 = 2.0.
3. Database table: 0.3 × 5 + 0.5 × 3 + 0.2 × 5 = 1.5 + 1.5 + 1.0 = 4.0.

The managed queue wins by 0.2. Now move each weight by 0.1. The weights no longer add to 1, so divide each total by their new sum. Raise the cost weight to 0.4 and the two leaders tie: each totals 4.5, and 4.5 / 1.1 = 4.09. Lower the risk weight to 0.4 instead and they tie again: 3.7 / 0.9 = 4.11. The lab breaks a tie by name, so it reports the database table as the winner. A tie is as bad as a flip: the scores no longer choose. Table 78.3 sets the result out.

**Table 78.3.** Weighted options and a sensitivity test

| Option | Score at the stated weights | Score if the cost weight rises by 0.1 | Score if the risk weight falls by 0.1 |
| --- | --- | --- | --- |
| Managed queue | 4.2 | 4.09 | 4.11 |
| Database table | 4.0 | 4.09 | 4.11 |
| Own broker | 2.0 | 2.00 | 2.00 |

The choice is a close call. The decision record says so, marks the status provisional and names the trigger that reopens it. The lab reproduces these numbers in section 78.7.

*Steps to check the table.*

1. Score the database table at the stated weights: 0.3 × 5 + 0.5 × 3 + 0.2 × 5 = 1.5 + 1.5 + 1.0.
2. Add them: 4.0.
3. Subtract from the managed queue's 4.2 to get the gap: 0.2, the margin the sensitivity test then probes.

*Try it with.* Change the weights to 0.2 for cost, 0.6 for risk and 0.2 for skills. Score the managed queue and the database table, and say whether the gap grows or shrinks.

## 78.5 Trade-offs in practice: How much to write and how much to score

- *Short or complete.* A record with six fields is read; a record with twenty is skipped. Keep the fields that a stranger needs a year later and drop the rest.
- *Score or discuss.* Scoring forces the criteria into the open, but it gives false precision. Use it to find the disagreement, not to end it. Choose this when the team disagrees about the criteria and needs them in the open; choose a short discussion when the options are few and the cost of a wrong choice is small.
- *Trace everything or the risky parts.* A full traceability table costs upkeep. Trace the requirements whose failure would hurt most, and widen the table when changes start to surprise you. Trace more when a change in one place has hurt another before; choose the risky parts only when the team is small and requirements are stable.
- *Decide now or wait.* Waiting costs time and deciding early can cost a rebuild. Decide provisionally, name the fact you wait for and set the trigger.

## 78.6 Common mistakes: Five ways a record or a trace fails

- *No alternatives.* A record with one option is an announcement, not a decision. List at least two options and do nothing.
- *Weights chosen after the favourite.* If the weights are adjusted until the preferred option wins, the score proves nothing. Fix the weights first and run the sensitivity test.
- *A firm status for a guess.* A choice resting on an unchecked assumption is provisional. Mark it so, and write the assumption beside it.
- *A trace written once.* A table that was right at launch and never updated hides the orphans that later changes created. Re-check it at each release.
- *A diagram with no question.* Drawing every diagram type wastes time. Pick the one that answers the question in hand.

## 78.7 The lab: Weigh the options and find the orphans in a trace

*Goal.* Score three options, test whether the winner is safe, check a decision record for missing fields and report the orphans in a planted traceability file.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch78_decisions/decisions.py`; run it from the repository root with `python -m labs.ch78_decisions.decisions`. The data are the three options and weights from section 78.4, one decision record and a planted trace with three kinds of orphan.

*Options.* `--delta 0.1` sets the size of each weight move in the sensitivity test (default 0.1) and `--cost-weight 0.3` sets the weight given to cost (default 0.3). The other weights stay fixed.

*Steps.*

1. Run the command above and read the three scores.
2. Read the sensitivity line and note which weight moves change the winner.
3. Read the close-call line: two options that differ by one point in opposite directions. The winner flips when the cost weight rises or the risk weight falls.
4. Read the orphans line, which Figure 78.1 draws.
5. Answer the exercises, then write the decision record for a choice in your own system.

*Results to expect (from the lab).*

```text
managed queue: 4.2
database table: 4.0
own broker: 2.0
sensitivity:
  [{'weight': 'cost', 'change': 0.1, 'flips_to': 'database table'},
   {'weight': 'risk', 'change': -0.1, 'flips_to': 'database table'}]
close call:
  [{'weight': 'cost', 'change': 0.1, 'flips_to': 'B'},
   {'weight': 'risk', 'change': -0.1, 'flips_to': 'B'}]
orphans:
  {'requirements_without_test': ['R3'],
   'tests_without_requirement': ['T3'],
   'design_without_need': ['D2', 'D3']}
record problems: none
```

The planted trace has three requirements and three tests. Requirement R3 has no test, test T3 points to a requirement that does not exist, and design items D2 and D3 point to nothing that traces back to a need. Each orphan is a question for the team: add the test, remove it or find the need.

*When your result differs.* The lab has no random part, so the scores and orphans must match exactly. If they differ, check that you used `--delta 0.1 --cost-weight 0.3`; if only the sensitivity lines differ, check that the other two weights have kept the values in section 78.4.

*Limits of the lab.* The three options, the weights and the planted trace are chosen to make the points visible. Real scores are judgements that people dispute, and a real trace has hundreds of rows kept in several places.

## 78.8 Exercises and review questions: Recall the fields, weigh the options, trace the gaps

The answers are under Chapter 78 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Name the three statuses of a decision and say what each means.
2. Why does a decision record list do nothing as an option?
3. What are the three kinds of orphan?

*Apply*

4. In section 78.4 the risk weight falls from 0.5 to 0.4. What happens to the two top options, and what does that tell the team?
5. A design item points to a requirement that points to no need. Is it an orphan, and which list in the lab reports it?

*Extend the lab*

6. Run `python -m labs.ch78_decisions.decisions --cost-weight 0.4`. Which options now tie, and what should the decision record say?
7. Run the lab with `--delta 0.05`. Does the winner stay stable, and what does a smaller move tell you about the choice?

*Diagnose*

8. Two options score 4.11 and 4.09, and the team records the higher one as a firm decision. Find the error.

*Interview question*

9. "You inherit a system and no one knows why it was built this way. How do you find out, and what do you leave behind for the next person?"

*Write your own*

10. Choose a purchase you face at home, on a farm or at work, such as a pump or a printer. Score two real options and doing nothing on three weighted criteria, then move each weight by 0.1 and say whether the winner holds.

## 78.9 Design record: A traceability table for the SMS fee receipt

The one-page design document for the receipts (template in Appendix A) has to show, before release, which needs have a test behind them. Table 78.4 does that for two needs.

**Table 78.4.** Traceability table for the SMS fee receipt

| Need | Requirement | Design item | Test | Orphan? |
| --- | --- | --- | --- | --- |
| N1: parents know a fee was received | R1: an SMS receipt within 60 seconds of payment | D1: managed queue (the kind chosen in Table 78.1) | T1: send a test payment and time the SMS | No |
| N2: no receipt is lost | R2: a receipt survives a restart of the service | D2: queue persists messages | T2: restart during a send and count receipts | No |
| N2: no receipt is lost | R3: a failed send is retried | None | None | Yes: no test, no design |

Row 3 is an open question: R3 is an orphan, like the R3 the lab reports, and someone must add a test or drop the requirement. Beneath the table the document states the assumptions (volume stays under 50,000 messages a month) and the non-goals (no retry across a provider outage longer than one hour). For a choice of your own, begin with the need that would hurt most if it failed, and replace the volume and the outage hour with your own limits.

## 78.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Keep decision records in the repository beside the code, one file each, so that a change to the code and its reason travel together. Real teams use a short template and link each record to the ticket that raised it. A trace table kept in a spreadsheet drifts; generate it from identifiers in the requirements, code comments and test names where you can. Review a decision at its revisit trigger even if nothing has gone wrong.

*Review checklist.*

- Does each decision record have a status, an owner and a revisit trigger?
- Are at least two options and do nothing listed?
- Were the weights fixed before the scores, and was the sensitivity test run?
- Does every requirement have a test, and every test a requirement?
- Does the design document list assumptions and non-goals?
- Does each diagram answer a question the reader has?

*Failure stories.* In the lab, the managed queue wins at 4.2 against 4.0, yet raising the cost weight or lowering the risk weight by 0.1 brings the database table level. A record that said only "managed queue" would hide how close the call was.

*Further reading.* Marian Petre and André van der Hoek on provisional decisions and alternatives; Alan Dennis, Barbara Haley Wixom and David Tegarden on matrices that expose gaps and on choosing diagrams; and Carter on keeping the reasons beside the system.

## 78.11 Summary: A decision is a record, and a design is a chain that can be checked

- Write each decision with a status, an owner, a revisit trigger and at least two options plus doing nothing.
- Fix the weights before scoring, then test whether a small move changes the winner.
- Write assumptions and non-goals in a one-page design document.
- Keep a traceability table and report the orphans at each release.
