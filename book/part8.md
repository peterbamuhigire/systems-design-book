# Part 8: Professional practice: the method behind the design

Parts 1 to 7 teach what to build and how to measure it. This part teaches the habits that make a design something other people can trust: asking what is needed before drawing anything, recording why a choice was made, knowing who might misuse a system, handling personal data and money with care, serving many customers from one system, running it live and testing it. The chapters run in the order a project meets these problems, but each names what it needs, so you may read them as you meet them.

Each chapter ends in a lab you run on your own machine and a design record you fill in for your own system. The labs use only the Python standard library and no network. Where a chapter touches law or prices it gives a source and a date, because those change and the book does not.

## Chapter 77: Requirements and quality scenarios

*Needs: Chapter F2 (the life of a system, from need to retirement), Chapter F10 (percentiles and estimates) and Chapter 2 (latency and throughput). You will meet: stakeholder, functional requirement, non-functional requirement, fit criterion, acceptance criterion, assumption, quality scenario. Time: about 1.5 hours to read, 1 hour for the lab.*

### 77.1 The problem: "It must be fast" cannot be built or tested

A clinic asks for an appointment service. The nurse says it must be fast. The developer builds it and tests it on an office network with one user, where every screen answers in 90 ms, and calls it done. On the first Monday, 40 people use it at once from a clinic with a 2G link, and the booking screen takes nearly two seconds. The nurse says it is not fast. The developer says it is. Neither is wrong, because nobody wrote down what "fast" meant, for whom, under what load, or how it would be measured. The question this chapter answers is: how do you turn a wish into a statement that a test can pass or fail?

### 77.2 Learning goals: Name who is asked, write a testable requirement and test it

By the end of this chapter you will be able to:

- name the stakeholders of a system and say what each wants;
- collect requirements by interview, observation and document analysis, and say which method found which one;
- write a functional requirement, and a quality requirement with a measure, a percentile, a unit and least, planned and best values;
- list the assumptions a requirement rests on, including language, connectivity and regulation;
- test a quality requirement against a simulated load and report pass or fail.

### 77.3 Core ideas: Stakeholders, requirement families and measurable quality

A **stakeholder** is a person or group who pays for, uses, runs, maintains or is bound by the system, or who is affected by it. The clinic's payer (the clinic owner) is not always its user (the nurse), and neither is the patient who gets the reminder, the operator who keeps it running, the maintainer who changes it or the regulator who sets the rules for health records. Each wants something different, and the payer's wish for low cost can fight the user's wish for speed. Figure 77.1 is drawn as a map of who must be asked.

*Diagram: Each stakeholder wants something different, and the payer is not always the user (diagram · find who to ask)*


Requirements come from three kinds of fieldwork. An *interview* asks people what they need; it finds the wishes people can say aloud. *Observation* watches people work; it finds what they do and never mention, such as the nurse who writes the booking on paper first because the screen is slow. *Document analysis* reads the forms, rules and reports already in use; it finds the fields and rules that must carry over. Use all three, because each finds what the others miss.

**Functional requirement.** A statement of something the system must do: "A nurse can book an appointment for a patient."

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

**Quality scenario.** One concrete situation that tests a quality requirement: who does what, under which conditions, and what response is measured. "When 40 nurses book at once on a 2G link, the booking screen answers within 800 ms at the 95th percentile" is a quality scenario. It names the source of the request, the load, the system and the measure, and it can be tested. Chapter F10 explains why the measure is a percentile and not an average: a few very slow bookings hide inside a good average.

The habit that sharpens these statements is to push each quality to its extreme and ask what breaks. If the clinic grew to 400 users, or the link dropped to nothing, which statements would still hold? The ones that fail are the ones whose assumptions you must write down.

### 77.4 Worked example: Turning "fast" into numbers the clinic can check

The nurse says the booking screen must be fast. Ask: fast for what, measured how, for how many, and what is not good enough? Ask again until each blank has a number.

1. *Measure:* the time from pressing Book to seeing the confirmation, called response time.
2. *Percentile:* 95. Nineteen bookings in twenty must meet the value; the slowest twentieth may not. A single worst case would be too strict to build for.
3. *Unit:* milliseconds (ms).
4. *Load and link:* 40 users at once, each booking about every 10 seconds, on a 2G link. These are assumptions, taken from the nurse's description of Monday morning and to be confirmed by observation.
5. *Values:* the nurse says over 1,200 ms is unusable, 800 ms feels fine and 500 ms would delight. These become least 1,200, planned 800, best 500.

The statement is set out in Table 77.2.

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

### 77.5 Trade-offs in practice: Precision, cost and how many requirements

- *Precise or flexible.* A single number is easy to test and hard to renegotiate. Least, planned and best values give room: meeting the planned value is a pass, falling between least and planned is a conversation and falling below least is a failure.
- *Many requirements or few.* Every quality statement costs a test and a design choice. Write fit criteria for the four or five qualities that decide whether the clinic succeeds, and leave the rest as short notes until they matter.
- *Ask early or build early.* Fieldwork takes days and a mistake found at that stage costs a conversation. The same mistake found after launch costs a rebuild. Ask first, but stop when new interviews stop finding new needs.
- *Percentile choice.* The 95th percentile suits a screen that people use every few seconds. A payment that must never be slow may need the 99th; a report run once a day may need only the median.

### 77.6 Common mistakes: Five ways to write requirements that cannot be tested

- *An adjective in place of a number.* "Fast", "secure" and "easy" cannot fail a test. Replace each with a measure, a unit and values.
- *An average where a percentile belongs.* An average of 300 ms can hide one booking in twenty that takes four seconds. State the percentile.
- *Asking only the payer.* The person who signs the cheque is rarely the person who uses the screen. Map the stakeholders and ask each.
- *Forgetting the local context.* A screen that needs fast broadband, or reads only in English, fails where it is used. Ask about language, connection and rules.
- *Hiding assumptions.* "40 users" is a guess until someone counts. Write it as an assumption so that it can be checked.

### 77.7 The lab: Write the requirements and test them against a simulated load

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

The good system passes with 306 ms to spare. The bad system's single slow worker takes 400 ms per booking while a booking arrives every 250 ms on average, so the queue grows without limit and the 95th percentile climbs far past the requirement. Figure 77.2 is drawn from the same run, as a chart of the two 95th percentiles against the planned value.

### 77.8 Exercises and review questions: Recall the families, test a statement, extend the lab

The answers are in `labs/ch77_requirements/ANSWERS.md`.

*Recall*

1. Name the five kinds of stakeholder in Figure 77.1 and say what each wants.
2. What three parts of a quality requirement make it a fit criterion?
3. Why is a percentile a better measure of response time than an average?

*Apply*

4. "The screen must be fast" fails several checks in the lab's requirements checker. Which four fields does it lack?
5. A requirement gives least 1,200 ms, planned 800 ms and best 500 ms. A test measures a 95th percentile of 950 ms. Is that a pass, a conversation or a failure?

*Extend the lab*

6. Add a third quality row for the reminder SMS (the time from the booking to the SMS being sent, 99th percentile, in seconds) and check that the table still reports no problems.
7. Run `python -m labs.ch77_requirements.requirements --users 400`. Does it still pass? Say which assumption in section 77.4 you have just broken.

*Interview question*

8. "A client tells you the new system must be user-friendly. What do you do next?"

### 77.9 Design record: A requirements table for the clinic service

The artefact here is a requirements table (template in Appendix A). Table 77.3 fills one from the lab.

**Table 77.3.** Requirements table for the clinic appointment service

| ID | Kind | Statement | Fit criterion | Evidence |
| --- | --- | --- | --- | --- |
| F1 | Functional | A nurse can book an appointment for a patient | Acceptance: the booking appears on the day's list | Fieldwork: observation |
| F2 | Functional | A patient gets an SMS reminder the day before | Acceptance: one SMS per booking, sent the day before | Fieldwork: interview |
| Q1 | Quality | The booking screen answers at 40 users on a 2G link | Response time, 95th percentile, ms; least 1,200, planned 800, best 500 | Lab: 494 ms (from the lab, seed 1) |
| Q2 | Quality | The service is up during clinic hours | Availability, %; least 98, planned 99.5, best 99.9 | Assumption: not measured |
| A1 | Assumption | 40 users at once is the Monday peak | To confirm by counting on a real Monday | Assumption |

Now do the same for your own system.

### 77.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Requirements change. Keep the table under version control with a date and a name against each change, and agree who may change a planned value. Real load is bursty and the real link varies, so measure on the real network before you promise a number. Quality values often depend on each other: a lower response time can cost more servers, and a higher availability can cost more money than the clinic will pay, so show the price beside the value.

*Review checklist.*

- Does every stakeholder in the map have at least one requirement?
- Does every quality row have a measure, percentile, unit and three values?
- Is each number marked as measured or as an assumption?
- Are language, connectivity and regulation asked about?
- Can each requirement be failed by a test that someone could run?
- Is there an owner who may change each planned value?

*Failure stories.* In the lab, a clinic booking screen with a 60 ms service time passes at 4 workers and fails by orders of magnitude at 1 worker with a 400 ms service time, so the same words, "answers within 800 ms", decide the design only once they carry a load and a percentile (from the lab, seed 1; the lab, not an outside incident).

*Further reading.* Alan Dennis, Barbara Haley Wixom and Roberta Roth on the fieldwork methods behind requirements; Marian Petre and André van der Hoek on stretching each quality to its extreme; and the essay on the stakeholder habit by Richard Monson-Haefel in 97 Things Every Software Architect Should Know.

### 77.11 Summary: A requirement is a number with a unit, a percentile and a test

- Ask every kind of stakeholder, and use interviews, observation and documents together.
- Write each quality requirement with a measure, a percentile, a unit and least, planned and best values.
- Write assumptions down, including language, connection and regulation.
- Test the requirement against a simulated load, and report pass or fail.


## Chapter 78: Decisions, design documents and traceability

*Needs: Chapter 77 (requirements with identifiers, so that a design can point to each one). You will meet: provisional decision, design document, non-goal, traceability, orphan, change impact. Time: about 1.5 hours to read, 1 hour for the lab.*

### 78.1 The problem: Nobody remembers why the queue was chosen

A school-fees team picks a managed queue to send SMS receipts. A year later a new developer finds the bill, sees a cheaper option and proposes a change. Nobody remembers what else was considered, what the team assumed about volume or who agreed. The old developer has left. The new one reverses the choice, the receipts stop for two days and the school owner asks who decided. The question this chapter answers is: how do you write a choice down so that it can be checked, revisited and traced to the need it serves?

### 78.2 Learning goals: Record a decision, weigh options, trace a design and find the gaps

By the end of this chapter you will be able to:

- write a decision record with a status, an owner, a revisit trigger and at least two options plus doing nothing;
- compare options with weights and run a sensitivity test to find out whether the choice would change;
- write a one-page design document with assumptions and non-goals;
- build a traceability table from need to requirement to design to test, and find the orphans;
- choose the diagram that answers a given question.

### 78.3 Core ideas: Status, options, traceability and the right diagram

A **decision record** (Chapter F2) holds the choice, the options rejected and the reason. Table 78.1 fills one in for the receipts queue. Three fields do most of the work: the status, the owner and the revisit trigger.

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

**Non-goal.** Something the design deliberately does not try to do, written down so that nobody expects it. "The queue does not retry across a provider outage longer than one hour" is a non-goal. It protects the team from a promise it never made.

Options are compared with weights. Give each criterion a weight, score each option from 1 to 5 against each criterion and take the weighted average. The result is a number, but the weights are opinions. A **sensitivity test** moves each weight a little and checks whether the winner changes. If a small move flips the winner, the choice is a close call, and the decision record should say so.

**Traceability.** The ability to follow each need to the requirement that states it, the design item that meets it and the test that checks it, and to follow the chain back again. It is kept as a table with one row per link.

**Orphan.** An item with a missing link: a requirement with no test, a test with no requirement, or a design item with no need. A requirement with no test cannot be shown to be met. A test with no requirement checks something nobody asked for. A design item with no need is cost with no purpose.

**Change impact.** The set of design items and tests that must be revisited when a need or requirement changes, found by following the traceability links from the changed item.

*Diagram: Traceability runs from need to requirement to design and test, and the gaps are the orphans (diagram · find where the chain breaks)*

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

### 78.4 Worked example: Scoring three ways to send SMS reminders

The team scores three options on cost, risk and skills, each from 1 (worst) to 5 (best). A higher score is better, so a cheap option scores high on cost. The weights are 0.3 for cost, 0.5 for risk and 0.2 for skills, because a lost reminder is the worst outcome.

1. Managed queue: 0.3 × 3 + 0.5 × 5 + 0.2 × 4 = 0.9 + 2.5 + 0.8 = 4.2.
2. Own broker: 0.3 × 2 + 0.5 × 2 + 0.2 × 2 = 0.6 + 1.0 + 0.4 = 2.0.
3. Database table: 0.3 × 5 + 0.5 × 3 + 0.2 × 5 = 1.5 + 1.5 + 1.0 = 4.0.

The managed queue wins by 0.2. Now move each weight by 0.1. Raising the cost weight to 0.4 brings the database table level with the managed queue at 4.09, and so does lowering the risk weight to 0.4, where both score 4.11. The lab breaks a tie by name, so it reports the database table as the winner. A tie is as bad as a flip: the scores no longer choose. Table 78.3 sets the result out.

**Table 78.3.** Weighted options and a sensitivity test

| Option | Score at the stated weights | Level or ahead if cost weight rises by 0.1 | Level or ahead if risk weight falls by 0.1 |
| --- | --- | --- | --- |
| Managed queue | 4.2 | No | No |
| Database table | 4.0 | Yes | Yes |
| Own broker | 2.0 | No | No |

The choice is a close call. The decision record says so, marks the status provisional and names the trigger that reopens it. The lab reproduces these numbers in section 78.7.

### 78.5 Trade-offs in practice: How much to write and how much to score

- *Short or complete.* A record with six fields is read; a record with twenty is skipped. Keep the fields that a stranger needs a year later and drop the rest.
- *Score or discuss.* Scoring forces the criteria into the open, but it gives false precision. Use it to find the disagreement, not to end it.
- *Trace everything or the risky parts.* A full traceability table costs upkeep. Trace the requirements whose failure would hurt most, and widen the table when changes start to surprise you.
- *Decide now or wait.* Waiting costs time and deciding early can cost a rebuild. Decide provisionally, name the fact you wait for and set the trigger.

### 78.6 Common mistakes: Five ways a record or a trace fails

- *No alternatives.* A record with one option is an announcement, not a decision. List at least two options and do nothing.
- *Weights chosen after the favourite.* If the weights are adjusted until the preferred option wins, the score proves nothing. Fix the weights first and run the sensitivity test.
- *A firm status for a guess.* A choice resting on an unchecked assumption is provisional. Mark it so, and write the assumption beside it.
- *A trace written once.* A table that was right at launch and never updated hides the orphans that later changes created. Re-check it at each release.
- *A diagram with no question.* Drawing every diagram type wastes time. Pick the one that answers the question in hand.

### 78.7 The lab: Weigh the options and find the orphans in a trace

*Goal.* Score three options, test whether the winner is safe, check a decision record for missing fields and report the orphans in a planted traceability file.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch78_decisions/decisions.py`; run it from the repository root with `python -m labs.ch78_decisions.decisions`. The data are the three options and weights from section 78.4, one decision record and a planted trace with three kinds of orphan.

*Options.* `--delta 0.1` sets the size of each weight move in the sensitivity test (default 0.1) and `--cost-weight 0.3` sets the weight given to cost (default 0.3). The other weights stay fixed.

*Steps.*

1. Run the command above and read the three scores.
2. Read the sensitivity line and note which weight moves change the winner.
3. Read the close-call line: two options that differ by one point in opposite directions flip with either move.
4. Read the orphans line, which Figure 78.1 draws.
5. Answer the exercises, then write the decision record for a choice in your own system.

*Results to expect (from the lab).*

```text
managed queue: 4.2
database table: 4.0
own broker: 2.0
sensitivity: [{'weight': 'cost', 'change': 0.1, 'flips_to': 'database table'}, {'weight': 'risk', 'change': -0.1, 'flips_to': 'database table'}]
close call: [{'weight': 'cost', 'change': 0.1, 'flips_to': 'B'}, {'weight': 'risk', 'change': -0.1, 'flips_to': 'B'}]
orphans: {'requirements_without_test': ['R3'], 'tests_without_requirement': ['T3'], 'design_without_need': ['D2', 'D3']}
record problems: none
```

The planted trace has three requirements and three tests. Requirement R3 has no test, test T3 points to a requirement that does not exist, and design items D2 and D3 point to nothing that traces back to a need. Each orphan is a question for the team: add the test, remove it or find the need.

### 78.8 Exercises and review questions: Recall the fields, weigh the options, trace the gaps

The answers are in `labs/ch78_decisions/ANSWERS.md`.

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

*Interview question*

8. "You inherit a system and no one knows why it was built this way. How do you find out, and what do you leave behind for the next person?"

### 78.9 Design record: A traceability table for the receipts reminder

The artefact here is a one-page design document, with a traceability table at its centre (template in Appendix A). Table 78.4 traces one need through to its test.

**Table 78.4.** Traceability table for the SMS reminder

| Need | Requirement | Design item | Test | Orphan? |
| --- | --- | --- | --- | --- |
| N1: parents know a fee was received | R1: an SMS receipt within 60 seconds of payment | D1: managed queue (Table 78.1) | T1: send a test payment and time the SMS | No |
| N2: no receipt is lost | R2: a receipt survives a restart of the service | D2: queue persists messages | T2: restart during a send and count receipts | No |
| N2: no receipt is lost | R3: a failed send is retried | None | None | Yes: no test, no design |

Row 3 is the gap the table exists to show. Beneath the table the one-page document states the assumptions (volume stays under 50,000 messages a month) and the non-goals (no retry across a provider outage longer than one hour). Now do the same for a choice in your own system.

### 78.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Keep decision records in the repository beside the code, one file each, so that a change to the code and its reason travel together. Real teams use a short template and link each record to the ticket that raised it. A trace table kept in a spreadsheet drifts; generate it from identifiers in the requirements, code comments and test names where you can. Review a decision at its revisit trigger even if nothing has gone wrong.

*Review checklist.*

- Does each decision record have a status, an owner and a revisit trigger?
- Are at least two options and do nothing listed?
- Were the weights fixed before the scores, and was the sensitivity test run?
- Does every requirement have a test, and every test a requirement?
- Does the design document list assumptions and non-goals?
- Does each diagram answer a question the reader has?

*Failure stories.* In the lab, the managed queue wins at 4.2 against 4.0, yet a 0.1 move in the cost or risk weight brings the database table level, so a record that said only "managed queue" would hide how close the call was (from the lab; the lab, not an outside incident).

*Further reading.* Marian Petre and André van der Hoek on provisional decisions and alternatives; Alan Dennis, Barbara Haley Wixom and Roberta Roth on matrices that expose gaps and on choosing diagrams; and Carter on keeping the reasons beside the system.

### 78.11 Summary: A decision is a record, and a design is a chain that can be checked

- Write each decision with a status, an owner, a revisit trigger and at least two options plus doing nothing.
- Fix the weights before scoring, then test whether a small move changes the winner.
- Write assumptions and non-goals in a one-page design document.
- Keep a traceability table and report the orphans at each release.
