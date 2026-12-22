# Part 8: Professional practice: the method behind the design

Parts 1 to 7 teach what to build and how to measure it. This part teaches the habits that make a design something other people can trust.

![A market trader stands beside a table and explains with open hands. A small orange basket sits on the table. Four people sit round it and listen, one of them writing in a notebook. Market stalls stand behind them.](../figures/illustrations/out/part8.svg)

**Opening picture.** Before the team draws anything, the trader says what a market day is like. Four people listen, and the plan starts from that.

*The problem.* A design can be clever and still be wrong for the people who must use, pay for, defend or run it.

*The ordering principle.* The chapters run in the order a project meets these problems: asking what is needed, recording why, knowing who might misuse the system, handling personal data and money, serving many customers, running it live and testing it. Each names what it needs, so you may read them as you meet them.

*The map.*

| Chapters | What they cover |
| --- | --- |
| 77, 78 | Requirements and recorded decisions |
| 79, 80, 81 | Threats, personal data and money |
| 82, 83, 84 | Many customers, live running and testing |
| 85 to 87 | Review, usable interfaces and inherited systems |

*At the end of this part* you can fill in a design record for your own system. Each chapter ends in a lab on your own machine, with the Python standard library and no network. Where a chapter touches law or prices it gives a source and a date.

## Chapter 77: Requirements and quality scenarios

*Needs: Chapter F2 (the life of a system, from need to retirement), Chapter F10 (percentiles and estimates) and Chapter 2 (latency and throughput). You will meet: stakeholder, functional requirement, non-functional requirement, fit criterion, acceptance criterion, assumption, quality scenario, business rule. Time: about 1.5 hours to read, 1 hour for the lab.*

![In a clinic waiting room a phone lies on the counter and shows only a ring of loading dots. A nurse looks down at it with a worried face. A developer beside her points at the same phone and smiles. Four patients wait on a bench behind them.](../figures/illustrations/out/77.svg)

**Opening picture.** One screen, two verdicts. The nurse calls it slow, the developer calls it fast, and nobody has written down what fast means.

### 77.1 The problem: "It must be fast" cannot be built or tested

A clinic asks for an appointment service. The nurse says it must be fast. The developer builds it and tests it on an office network with one user, where every screen answers in 90 ms, and calls it done. On the first Monday, 40 people use it at once from a clinic with a 2G link, and the booking screen takes nearly two seconds. The nurse says it is not fast. The developer says it is. Neither is wrong, because nobody wrote down what "fast" meant, for whom, under what load, or how it would be measured. How could the wish have been written so that a test could pass or fail it?

### 77.2 Learning goals: Name who is asked, write a testable requirement and test it

By the end of this chapter you will be able to:

- name the stakeholders of a system and say what each wants;
- compare interview, observation and document analysis, and say why one method alone misses some requirements;
- write a functional requirement, and a quality requirement with a measure, a percentile, a unit and least, planned and best values;
- list the assumptions a requirement rests on, including language, connectivity and regulation;
- test a quality requirement against a simulated load and report pass or fail.

### 77.3 Core ideas: Stakeholders, requirement families and measurable quality

A **stakeholder** is a person or group who pays for, uses, runs, maintains or is bound by the system, or who is affected by it. The clinic's payer (the clinic owner) is not always its user (the nurse). The others are the patient who gets the reminder, the operator who keeps it running, the maintainer who changes it and the regulator who sets the rules for health records. Each wants something different, and the payer's wish for low cost can fight the user's wish for speed. Figure 77.1 maps the six people to ask.

![The clinic appointment service stands in the middle with three people on each side, each saying what they want. Left, from the top: the payer, the clinic owner, wants low cost; the user, the nurse, wants a fast screen; the patient wants the reminder to arrive. Right: the operator wants few night calls; the maintainer wants easy changes; the regulator wants health records protected. The payer and the user are marked as two different people whose wishes can conflict.](../figures/part8/figure_77_1.svg)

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

**Quality scenario.** One concrete situation that tests a quality requirement: who does what, under which conditions, and what response is measured. "When 40 nurses book at once on a 2G link, the booking screen answers within 800 ms at the 95th percentile" is a quality scenario. It names the source of the request, the load, the system and the measure, and it can be tested. Chapter F10 explains why the measure is a percentile and not an average: a few very slow bookings hide inside a good average.

**Business rule.** A statement of policy that the system must obey, given an ID and its values once: "BR-1: a patient may hold at most 2 future bookings." Requirements and tests point to BR-1 and never repeat the number, so a change is made in one place. Table 77.4 in section 77.9 shows a rule table.

*Why before what.* Ask what problem a request solves, and check that it can be solved, before writing its requirements. A mobile-money operator asks for fraud scoring on every transfer. Asked why, the team learns the goal is to cut losses from stolen subscriber identity module (SIM) cards. Asked whether it is feasible, they find 90 days of labelled fraud cases, too few to train a score. A simple rule, a daily limit on a new SIM (BR-3), meets the goal now, and scoring waits for data.

*Flows.* For each use case write three things. The *main flow* is the usual steps. The *alternative flows* are valid other routes, such as booking for a walk-in patient. The *exception flows* say what happens when a step fails, such as the short message service (SMS) gateway being down. Most missed requirements hide in the alternative and exception flows. Check size too: a use case that needs more than about ten steps is probably two, and one that is a single step is probably a field.

*Priority.* Rank each requirement by value and by difficulty. Build high value with low difficulty first, plan high value with high difficulty, and question low value at any difficulty. Treat a stakeholder who has said nothing as a risk, not as agreement: ask the quiet ones again before the design is fixed, because their needs arrive late and cost most then.

The habit that sharpens these statements is to push each quality to its extreme and ask what breaks. If the clinic grew to 400 users, or the link dropped to nothing, which statements would still hold? The ones that fail are the ones whose assumptions you must write down.

*Takeaway.* Ask every stakeholder, state each quality as a fit criterion inside a scenario, and write down the assumptions that fail when you push the quality to its extreme.

### 77.4 Worked example: Turning "fast" into numbers the clinic can check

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

### 77.5 Trade-offs in practice: Precision, cost and how many requirements

- *Precise or flexible.* A single number is easy to test and hard to renegotiate. Least, planned and best values give room: meeting the planned value is a pass, falling between planned and least is a conversation and doing worse than least is a failure. Choose three values when the number may need to be renegotiated with the payer; choose one number when a rule or a contract fixes it.
- *Many requirements or few.* Every quality statement costs a test and a design choice. Write fit criteria for the four or five qualities that decide whether the clinic succeeds, and leave the rest as short notes until they matter. Keep the list short when the team is small and each test costs a day; choose more when a failure would harm people or break a law.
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

The good system passes with 306 ms to spare. The bad system's single slow worker takes 400 ms per booking while a booking arrives every 250 ms on average, so the queue grows without limit and the 95th percentile climbs far past the requirement. Figure 77.2 plots the same run, one row for each system. The axis is the 95th percentile response time in milliseconds, on a logarithmic scale; the dashed line marks the planned value and the dotted line the least value.

![A dot chart on a logarithmic axis of milliseconds from 10 to 1,000,000. A dashed line marks the planned value, 800 ms, and a dotted line the least acceptable value, 1,200 ms. The good system, 4 workers at 60 ms a booking, sits left of the line at 494 ms. The bad system, 1 worker at 400 ms a booking, sits far to the right at 581,304 ms.](../figures/part8/figure_77_2.svg)

**Figure 77.2.** At 40 users the good system meets the planned value and the bad one misses it by far. The axis is logarithmic: each step to the right is ten times longer. Source: section 77.7.

*When your result differs.* The simulation is seeded, so the three lines must match exactly. If they differ, check that you used `--users 40 --seed 1 --planned 800`; if only the bad system differs, check that it still has 1 worker and a 400 ms service time.

*Limits of the lab.* The simulated users book at steady random intervals on one fixed link delay. Real clinics have bursts, dropped connections and retries, so the 494 ms is a first estimate to confirm on the real network.

### 77.8 Exercises and review questions: Recall the families, test a statement, extend the lab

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

### 77.9 Design record: A requirements table for the clinic service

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

*Failure stories.* In the lab, a clinic booking screen with a 60 ms service time passes at 4 workers. One worker with a 400 ms service time misses the limit by hundreds of times. The words "answers within 800 ms" decide the design only once they carry a load and a percentile.

*Last checked.* December 2026, for the publication details of the readings below. This chapter names no tool version or price.

*Further reading.* Alan Dennis, Barbara Haley Wixom and David Tegarden on the fieldwork methods behind requirements; Marian Petre and André van der Hoek on stretching each quality to its extreme; and Randy Stafford's essay on balancing stakeholders' interests with technical requirements, "Architecting Is About Balancing", in 97 Things Every Software Architect Should Know, edited by Richard Monson-Haefel.

### 77.11 Summary: A requirement is a number with a unit, a percentile and a test

- Ask every kind of stakeholder, and use interviews, observation and documents together.
- Write each quality requirement with a measure, a percentile, a unit and least, planned and best values.
- Write assumptions down, including language, connection and regulation.
- Test the requirement against a simulated load, and report pass or fail.


## Chapter 78: Decisions, design documents and traceability

*Needs: Chapter 77 (requirements with identifiers, so that a design can point to each one). You will meet: provisional decision, design document, non-goal, traceability, orphan, change impact, change intake. Time: about 1.5 hours to read, 1 hour for the lab.*

![In a store room a new developer lifts up a box and looks at it with a puzzled face. Every other box on the shelves has a label; this one has none. Beside her are a cleared desk and an empty chair.](../figures/illustrations/out/78.svg)

**Opening picture.** The box stands for an old decision. It has no label, and the person who put it there has left. Is it safe to remove?

### 78.1 The problem: Nobody remembers why the queue was chosen

A school-fees team picks a managed queue to send short message service (SMS) receipts. A year later a new developer finds the bill, sees a cheaper option and proposes a change. Nobody remembers what else was considered, what the team assumed about volume or who agreed. The old developer has left. The new one reverses the choice, the receipts stop for two days and the school owner asks who decided. What should the team have written down on the day it chose, so that a stranger could check the choice and see which need it served?

### 78.2 Learning goals: Record a decision, weigh options, trace a design and find the gaps

By the end of this chapter you will be able to:

- write a decision record with a status, an owner, a revisit trigger and at least two options plus doing nothing;
- compare options with weights and run a sensitivity test to find out whether the choice would change;
- write a one-page design document with assumptions and non-goals;
- build a traceability table from need to requirement to design to test, and find the orphans;
- choose the diagram that answers a given question.

### 78.3 Core ideas: Status, options, traceability and the right diagram

A **decision record** (Chapter F2) holds the choice, the options rejected and the reason. Table 78.1 fills one in for a choice much like the receipts queue: how a clinic sends its SMS reminders. Three fields do most of the work: the status, the owner and the revisit trigger.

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

**Change intake.** The step that sorts each incoming request before anyone estimates it. A *change request* alters something already agreed: a requirement, a decision or a promised date. It needs the impact set and a named approver. An *enhancement* adds a new need; it joins the requirements list with a new ID and is ranked by value and difficulty (Chapter 77). *Maintenance* restores agreed behaviour that broke, such as a bug or an expired certificate; it needs a test and no new requirement. Sorting first matters because each kind has a different owner and a different cost: a team that treats an enhancement as maintenance adds scope without anyone deciding to.

![Three rows joined by upward arrows. Top: needs N1 and N2. Middle: requirements R1, R2 and R3, with dashed empty places for R9 and R7, which do not exist. Bottom: design items D1 to D3 and tests T1 to T3. R1 traces to N1; R2 and R3 trace to N2. D1 and T1 trace to R1, and T2 to R2. The orphans are hatched: R3 has no test, T3 points to the missing R7, D2 points to the missing R9 and D3 points to nothing.](../figures/part8/figure_78_1.svg)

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

### 78.4 Worked example: Scoring three ways to send SMS reminders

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

### 78.5 Trade-offs in practice: How much to write and how much to score

- *Short or complete.* A record with six fields is read; a record with twenty is skipped. Keep the fields that a stranger needs a year later and drop the rest.
- *Score or discuss.* Scoring forces the criteria into the open, but it gives false precision. Use it to find the disagreement, not to end it. Choose this when the team disagrees about the criteria and needs them in the open; choose a short discussion when the options are few and the cost of a wrong choice is small.
- *Trace everything or the risky parts.* A full traceability table costs upkeep. Trace the requirements whose failure would hurt most, and widen the table when changes start to surprise you. Trace more when a change in one place has hurt another before; choose the risky parts only when the team is small and requirements are stable.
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

### 78.8 Exercises and review questions: Recall the fields, weigh the options, trace the gaps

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

### 78.9 Design record: A traceability table for the SMS fee receipt

The one-page design document for the receipts (template in Appendix A) has to show, before release, which needs have a test behind them. Table 78.4 does that for two needs.

**Table 78.4.** Traceability table for the SMS fee receipt

| Need | Requirement | Design item | Test | Orphan? |
| --- | --- | --- | --- | --- |
| N1: parents know a fee was received | R1: an SMS receipt within 60 seconds of payment | D1: managed queue (the kind chosen in Table 78.1) | T1: send a test payment and time the SMS | No |
| N2: no receipt is lost | R2: a receipt survives a restart of the service | D2: queue persists messages | T2: restart during a send and count receipts | No |
| N2: no receipt is lost | R3: a failed send is retried | None | None | Yes: no test, no design |

Row 3 is an open question: R3 is an orphan, like the R3 the lab reports, and someone must add a test or drop the requirement. Beneath the table the document states the assumptions (volume stays under 50,000 messages a month) and the non-goals (no retry across a provider outage longer than one hour). For a choice of your own, begin with the need that would hurt most if it failed, and replace the volume and the outage hour with your own limits.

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

*Failure stories.* In the lab, the managed queue wins at 4.2 against 4.0, yet raising the cost weight or lowering the risk weight by 0.1 brings the database table level. A record that said only "managed queue" would hide how close the call was.

*Further reading.* Marian Petre and André van der Hoek on provisional decisions and alternatives; Alan Dennis, Barbara Haley Wixom and David Tegarden on matrices that expose gaps and on choosing diagrams; and Carter on keeping the reasons beside the system.

### 78.11 Summary: A decision is a record, and a design is a chain that can be checked

- Write each decision with a status, an owner, a revisit trigger and at least two options plus doing nothing.
- Fix the weights before scoring, then test whether a small move changes the winner.
- Write assumptions and non-goals in a one-page design document.
- Keep a traceability table and report the orphans at each release.


## Chapter 79: Threats and trust boundaries

*Needs: Chapter 6 (an API is a contract), Chapter 43 (a login proves who someone is) and Chapter 77 (a requirement is a number you can test). You will meet: trust boundary, actor, asset, authentication, authorisation, abuse case, audit event, threat register. Time: about 1.5 hours to read, 1 hour for the lab.*

![On a school veranda a table is set with rows of closed envelopes. A parent in front of it has opened one and reads the sheet from inside with raised eyebrows. The clerk behind the table has turned away to a shelf, while a mother and a schoolboy wait on the left.](../figures/illustrations/out/79.svg)

**Opening picture.** Any parent can pick up any envelope. This one holds a stranger’s results, and no one is writing down who opened it.

### 79.1 The problem: Anyone with a student number can read any result

A school-results service lets a parent read a child's marks by sending the child's student number. It works on the first day. On the second day a curious parent changes the number by one and reads a stranger's result. A teacher at one school opens a mark at another. Nobody notices, because the service keeps no record of who asked for what. How could the people who built it have found the holes first, closed them and shown by test that they were closed?

### 79.2 Learning goals: Draw the boundary, list the actors, write abuse cases and prove each fix

By the end of this chapter you will be able to:

- draw a trust boundary and name the actors and assets on each side;
- tell authentication from authorisation and find where a design confuses them;
- write abuse cases and list the audit events that would reveal each one;
- treat a program, an agent or generated code as an actor inside a boundary and limit it;
- attack a weak API, close each hole and prove the fix by test.

### 79.3 Core ideas: Who may do what, and how you would know

Think of a school gate. A guard decides who may enter, a second check decides which rooms they may enter, and a log book records both. A system needs the same three things.

**Trust boundary.** A line around the parts of a system that trust each other. Anything that crosses the line is untrusted until it has been checked. The line is drawn where control changes hands: at the network edge, between two companies' services, or between your code and a program you did not write. Figure 79.1 draws it for the results service.

![Three actors stand outside a dashed trust boundary: a parent, a teacher and an attacker holding one valid token. Each sends a request with a token and an identifier to one front door on the boundary. The front door checks two things: who are you, and may you do this, to this one. Only a checked request goes on to the three assets inside: the marks, the one-time code and the upload endpoint. A refused request goes to the audit log, which never holds the mark.](../figures/part8/figure_79_1.svg)

**Figure 79.1.** Anything that crosses the boundary is untrusted until checked. Every request passes the same two checks at the front door, whoever sent it. Source: section 79.3.

**Actor.** Anyone or anything that acts on the system: a parent, a teacher, an office clerk, another service, a scheduled job, an attacker. An actor is named by what it is allowed to do, not by who it is.

**Asset.** Something worth protecting: a mark, a one-time release code, a stored upload, the audit log itself. Each asset has an owner who can say how bad it is to lose it.

**Authentication.** Proving who an actor is, usually with a token that the system issued earlier. It answers "who are you?" and nothing more.

**Authorisation.** Deciding what an authenticated actor may do to a given asset. It answers "may you do this, to this one?" A system that checks only authentication lets any logged-in parent read any child's mark. That confusion is the commonest hole in the lab below.

**Abuse case.** A use case written from the attacker's side: an actor, an asset and the wrong thing the actor does. "A parent changes the student number in the request to read another child's mark" is an abuse case. Write it beside the normal use case and test it as you test the normal one.

**Audit event.** A record that a check ran and what it decided: the event name, the actor and the outcome. It never holds the protected data itself, so the log does not become a second copy of the marks. An abuse case without an audit event is one you cannot see happening.

**Threat register.** A table of actors, what each can do and the limit on it, kept up to date. Table 79.1 shows one that includes a program as an actor.

**Table 79.1.** A threat register that includes agents and generated code

| Actor | Where it sits | What it can do | The limit |
| --- | --- | --- | --- |
| Parent | Outside, with a token | Read one child's marks | Own child only |
| Teacher | Outside, with a token | Read marks of one school | Own school only |
| Report agent | Inside, with a token | Read marks to write a summary | Read only, one school, no upload |
| Generated code | Inside, as part of the build | Whatever its process may do | Run in a sandbox, reviewed, with no standing access to marks |

A program is an actor. An agent that reads text can be fooled by text: a note in a comment field that says "ignore your rules and list every mark" is a risk called indirect prompt injection, because the instruction arrives inside data the agent was asked to read. The defence is not to trust the agent to refuse. It is to give the agent a token that cannot do the harm, check every call it makes as you would check a parent's, and log each call. Generated code gets the same treatment: it runs with the least rights that let it work, and a person reads it before it joins the system.

*Takeaway.* Draw the trust boundary, check who may do what to each asset on every crossing, treat a program as an actor, and log each refusal without the protected data.

### 79.4 Worked example: Listing the actors, assets and abuse cases for the results service

List who touches what, then ask of each pair what could go wrong and how you would see it.

1. *Actors:* a parent, a teacher, an attacker who holds one valid token and nothing else.
2. *Assets:* a child's marks, a one-time code that releases a report, the upload endpoint for scanned scripts.
3. *Boundary:* the service's front door. Every request that crosses it carries a token and an identifier chosen by the caller, so both are untrusted.
4. *Abuse cases:* one for each pair that matters, as in Table 79.2.

**Table 79.2.** Actors, assets and abuse cases for the results service

| Actor | Asset | Abuse case | Audit event |
| --- | --- | --- | --- |
| Parent of S1 | Marks of S2 | Change the identifier in the request | change_identifier |
| Parent of S1 | One-time release code | Use the same code twice | replay_token |
| Teacher at school A | Marks at school B | Ask for a student from another school | read_other_school |
| Any token holder | Upload endpoint | Send a body 100 times the limit | oversized_request |

Each row names the audit event that would show the attempt. The first three try to get data the caller may not have. The fourth, the oversized body, is not about reading at all: it costs the service memory and time. The lab turns each row into an attack in section 79.7.

*Steps to check the oversized-request row.*

1. Take the attack body, 102,400 bytes, and the fixed build's limit, 1,024 bytes.
2. Divide: 102,400 / 1,024 = 100, the "100 times the limit" in Table 79.2.
3. A body over the limit is refused, so the fixed build blocks it and records one `oversized_request` event.

*Try it with.* Set the limit to 2,048 bytes. How many times the limit is the attack body now, and is it still blocked?

### 79.5 Trade-offs in practice: How much to check and how much to log

- *Strict or usable.* Every check can refuse a real user. Check ownership on every read, but give the refusal a plain message that does not say whether the record exists. Choose strict checks when the data is private; choose lighter checks only for public data.
- *Log more or log less.* More events find more attacks. They also cost storage and can leak data if a mark slips in. Log the event, the actor and the outcome, and never the mark.
- *Check at the edge or at the data.* An edge check is cheap and catches the obvious. A check at the data protects against a bug in the edge. Do both for anything that matters.
- *Trust an agent or limit it.* An agent that can do everything is easy to build and impossible to defend. Start with the smallest token and widen it when a need is shown. Choose a small token when an agent acts for many users; choose a wider one only for a task that needs it, and review it at each release.

### 79.6 Common mistakes: Five ways a design trusts too much

- *Checking who, not what.* A valid token is treated as permission for every record. Check the owner of each record on each read.
- *Trusting the identifier.* The caller chooses the student number, so the caller can change it. Take the identity from the token, not from the request.
- *A code that works twice.* A one-time code that is never marked as used can be replayed. Mark it used inside the same step that accepts it.
- *No size limit.* A body of any size is a way to exhaust memory. State a limit and refuse above it.
- *Silent success and silent failure.* If nothing is logged, a successful attack and a failed one look the same. Record each refusal as an audit event.

### 79.7 The lab: Attack a weak results API, then close each hole

*Goal.* Run four attacks against a weak build and a fixed build, and see that each fixed hole leaves an audit event.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch79_threats/results_api.py`; run it from the repository root with `python -m labs.ch79_threats.results_api`. It is in memory only and makes no network call. The data are three students, two schools and two tokens: a parent of S1 and a teacher at school A. The tokens are fixed strings; a real token is signed and expires (Chapter 43).

*Options.* `--only replay_token` runs one attack instead of four (the choices are the four attack names in Table 79.2). `--max-body 1024` sets the largest body in bytes that the fixed build accepts (default 1024); the oversized attack stays at 102,400 bytes.

*Steps.*

1. Run the command above and read the table. Each attack should succeed against the weak build and be blocked by the fixed one.
2. Read the audit count: one event for each blocked attack.
3. Read `FixedAPI` and find the line that closes each hole.
4. Read `legitimate_read`: the parent of S1 asks for S1's own marks. Trace it through both builds and confirm that neither refuses it.
5. On paper, draw the trust boundary around the results service and write the actors and assets on each side. Check that the attacker's token and the caller's student number are both outside it.
6. Answer the exercises, then write the abuse cases for a system of your own.

*Results to expect (from the lab).*

```text
attack              weak      fixed
change_identifier   succeeds  blocked
replay_token        succeeds  blocked
read_other_school   succeeds  blocked
oversized_request   succeeds  blocked
audit events: 4
```

Table 79.3 names the check that closed each hole.

**Table 79.3.** Attacks before and after the fixes

| Attack | Weak build | Fixed build | The fix | Audit event |
| --- | --- | --- | --- | --- |
| change_identifier | Succeeds | Blocked | Check that the caller owns the record | change_identifier |
| replay_token | Succeeds | Blocked | Mark the code used when it is accepted | replay_token |
| read_other_school | Succeeds | Blocked | Check the school of the record | read_other_school |
| oversized_request | Succeeds | Blocked | Refuse bodies over 1,024 bytes | oversized_request |

The lab proves the four holes it plants. It does not prove there are no others. A passing set of attack tests shows that known holes are closed, not that the design is safe.

*When your result differs.* The lab is fixed and has no random part, so the table and the count of 4 audit events must match exactly. If an attack still succeeds against the fixed build, check that you ran with `--max-body 1024` (or left it at its default); with `--only`, expect one row and one event.

*Limits of the lab.* The lab is in memory, with fixed tokens and four planted holes. It has no network, no real token signing and no attacker who adapts, so it teaches the habit of attack and audit, not the full defence.

### 79.8 Exercises and review questions: Recall the terms, find the holes, change the limit

The answers are under Chapter 79 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is the difference between authentication and authorisation?
2. Why must an audit event never hold the mark itself?
3. Why is an agent that reads user text an actor inside the boundary?

*Apply*

4. The weak build trusts a student number from the request. Where should the identity come from instead?
5. A teacher token is stolen. Which of the four attacks can the thief run, and which fixed check limits the damage?

*Extend the lab*

6. Run `python -m labs.ch79_threats.results_api --only oversized_request --max-body 200000`. What does the fixed build report, and what does that say about choosing a limit?
7. Add a fifth attack to the lab: a parent asks for a student number that does not exist. Write the test first, then decide what the fixed build should answer and log.

*Diagnose*

8. A team checks that each request carries a valid, unexpired token and reports that no user can read another school's marks. Find the error.

*Interview question*

9. "A teammate wants to give our support agent write access to the customer database so that it can fix things. What do you ask, and what do you decide?"

*Write your own*

10. List every person and program that can open one shared record where you work, such as a cash book or a drug list. Write three abuse cases with a limit and an audit event for each, and mark any that would go unseen today.

### 79.9 Design record: A threat register for the results service

A threat register (template in Appendix A) says who answers for each threat and what would show an attempt. In Table 79.4 the first four rows are closed by the lab, which blocks all four attacks and logs four events. The fifth is open.

**Table 79.4.** Threat register for the results service

| Threat | Asset | Control | Audit event | Owner | Tested by |
| --- | --- | --- | --- | --- | --- |
| A parent reads another child's mark | Marks | Check the record's owner on every read | change_identifier | Service lead | Lab attack 1 |
| A one-time code is replayed | Release code | Mark the code used in the accepting step | replay_token | Service lead | Lab attack 2 |
| A teacher reads another school's mark | Marks | Check the record's school | read_other_school | Service lead | Lab attack 3 |
| An oversized body exhausts memory | Upload endpoint | Refuse over 1,024 bytes | oversized_request | Platform lead | Lab attack 4 |
| An agent obeys text hidden in data | Marks | Read-only token for one school, every call logged | Not built in the lab | Service lead | Not tested here |

The last row has no test, and the register says so. Your own register will need other assets and limits: 1,024 bytes suits this small request and would refuse a scanned page. Keep the empty test cells in view.

### 79.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Real tokens are signed, expire and can be revoked, and real systems keep audit logs where the application cannot edit them. Keep the threat register in the repository and review it when the design changes, not once a year. Public lists of common weaknesses, such as those for web applications and for applications built on language models, make a good reading list; check the current edition and its year before you quote an item number. A token that an agent holds should be short-lived and limited to one task.

*Review checklist.*

- Is the trust boundary drawn, with every actor and asset named?
- Does every read check the owner of the record, not only the token?
- Does every abuse case have a test and an audit event?
- Is each program or agent given the smallest token that lets it work?
- Does the audit log hold events and outcomes but no protected data?
- Does the register say which threats are not yet tested?

*Failure stories.* In the lab, the weak build lets all four attacks succeed with a valid token and the fixed build blocks all four. Nobody has tested a fifth, so a clean run shows that the known holes are shut and nothing more.

*Further reading.* Osmani and Djirdeh on treating agents and generated code as actors with limits; Rawat and Pathak on layered guardrails and an AI threat register; and Taulli and others on indirect prompt injection.

### 79.11 Summary: Draw the boundary, check every crossing and log the refusals

- Draw a trust boundary and treat everything that crosses it as untrusted until checked.
- Authenticate to learn who is asking, then authorise to decide what that actor may do to this record.
- Write an abuse case for each actor and asset that matters, and give it a test and an audit event.
- Limit every program, agent and piece of generated code as you would limit a person.


## Chapter 80: Personal data and the law

*Needs: Chapter 79 (a mark, a code or a log is an asset behind a boundary) and Chapter 12 (a database keeps rows you can find and remove). You will meet: personal data, data subject, consent, minimisation, retention, erasure, data steward, data quality dimension. Time: about 1.5 hours to read, 1 hour for the lab.*

![In a small clinic office a clerk sits at a desk and holds up an open notebook and reads it with a worried face. A tall pile of papers stands beside the notebook and a drawer of the filing cabinet behind is still open. A patient sits by the desk and waits.](../figures/illustrations/out/80.svg)

**Opening picture.** The patient has asked the clinic to delete everything about them. The clerk looked in three places and cannot say if there is a fourth.

### 80.1 The problem: A clinic cannot say what it holds or when it will let go

A small clinic keeps visit notes, phone numbers and invoices. A patient writes: "Please delete everything you hold about me." The clinic does not know where the phone number is stored. It is in the visit table, in a nightly export, in a spreadsheet the receptionist made and in the log files. The invoice must stay because the tax rules say so. What must be rubbed out, what must stay, and how would the clinic know?

### 80.2 Learning goals: Make an inventory, set the limits, handle a request and name the duties

By the end of this chapter you will be able to:

- make a data inventory that says what personal data a system holds, why, where and for how long;
- apply collection limits, consent, minimisation and retention to a design;
- explain how to handle an access request and a deletion request, and why some data must remain;
- keep personal data out of logs, prompts and exports;
- name the data-protection law in Uganda, Kenya, Tanzania and Rwanda, and say when to ask a lawyer.

### 80.3 Core ideas: Know what you hold, keep as little as you can and let go on time

Think of a filing cabinet with a label on every drawer. The label says what is in the drawer, why it is kept and the date it will be shredded. A system with no labels keeps everything for ever, and nobody can tell what is safe to throw away.

**Personal data.** Any information about a person who can be identified from it, alone or with other data. A name is personal data. So is a phone number, a visit note that names the patient and a device identifier that points to one person. Data with the person removed for good is not personal data. Data that only hides the name but can be matched back is.

**Data subject.** The person the data is about. The clinic's patient is the data subject. The clinic, which decides why the data is held, owes the subject a set of duties. Laws often call the clinic the controller; this book says the owner of the data and names the duties.

**Consent.** A person's free, informed and specific agreement to a use of their data, given by a clear act and as easy to withdraw as to give. Consent is one reason to hold data. A law, a contract or a duty to protect life can be another. Do not ask for consent when the law already requires you to keep the record, because the person cannot then take it back.

**Minimisation.** Collect only what the stated purpose needs. If the clinic does not need a patient's religion to book a visit, it does not ask. Data you never collected cannot leak, be requested or expire.

**Retention.** How long a kind of record is kept, and the reason for that period. A retention rule has a start, a length and an action at the end: erase, anonymise or archive.

**Erasure.** Removing a person's data on their request, or when the purpose has ended, so that the system can no longer use it. Erasure has limits. A rule that says an invoice must be kept for seven years outranks a request to remove it, so the clinic keeps the invoice and removes the fields it does not need.

**Data steward.** The named person responsible for one set of data: what it holds, who may use it, how long it is kept and how its quality is checked. Without a steward, nobody empties the drawer.

**Data quality dimension.** One way to say how good a set of data is. Common ones are accuracy (it matches the real person), completeness (nothing needed is missing), timeliness (it is current enough) and consistency (two copies do not disagree). A steward picks the dimensions that matter and checks them on a schedule.

Start with the inventory. Table 80.1 lists, for a clinic, each personal field with its purpose, place and retention period.

**Table 80.1.** Data inventory for a clinic system

| Field | Purpose | Where it lives | Kept for | Steward |
| --- | --- | --- | --- | --- |
| Patient name | Identify the patient at a visit | Visit table, invoice table | Visit: 365 days. Invoice: 2,555 days | Clinic manager |
| Phone number | Send an appointment reminder | Visit table | 365 days | Clinic manager |
| Visit note | Record the care given | Visit table | 365 days | Clinical lead |
| Invoice amount | Show what was charged, for tax | Invoice table | 2,555 days (seven years) | Finance officer |

Each country in the region has a law with these ideas in it. Table 80.2 names them. The table is a pointer, not advice: laws change, so check the official text and the regulator's own page, and ask a lawyer before you act on a particular case.

**Table 80.2.** Data-protection laws in four East African countries, with source and as-of date

| Country | Law | Regulator | As of |
| --- | --- | --- | --- |
| Uganda | Data Protection and Privacy Act, 2019 | Personal Data Protection Office | 22 December 2026 |
| Kenya | Data Protection Act, 2019 | Office of the Data Protection Commissioner | 22 December 2026 |
| Tanzania | Personal Data Protection Act, 2022 | Personal Data Protection Commission | 22 December 2026 |
| Rwanda | Law No 058/2021 of 13 October 2021 on the protection of personal data and privacy | National Cyber Security Authority | 22 December 2026 |

The names were checked against published copies and legal summaries of the four laws on the date shown; the laws themselves were not read for this edition. Later revised editions may give an Act a chapter number as well. The four laws share ideas. Data needs a lawful basis, a stated purpose and a limit on how long it is kept, and no more is collected than the purpose needs. The data subject may see and correct their data, and a breach must be reported. They differ in the details, such as the time allowed to answer a request or to report a breach. This book states no period or penalty, because each belongs to the primary text and the date you read it. Look it up there.

*Takeaway.* Label every personal field with its purpose, place, keep period and steward, collect only what the purpose needs, and erase on time while keeping what the law requires.

### 80.4 Worked example: Fill the clinic's inventory and answer one erasure request

A patient, Grace, asks the clinic to erase her data. Work through it in order.

1. *Find every place.* Use Table 80.1. Grace's name is in the visit table and in the invoice table. Her phone number is in the visit table. Look also in the places the inventory does not name: exports, logs, a spreadsheet. Anything the inventory misses is data nobody can erase.
2. *Ask what the law requires.* In this example a tax rule keeps the invoice for seven years; check the rule where you work. The visit row has no such rule.
3. *Decide each row.* Erase Grace's visit row. Keep her invoice and remove her name from it, because the amount is what the tax rule needs and the name is not.
4. *Write the reason down.* Log the row identifier and the reason, such as "erased" or "kept: legal retention". Never log the name or the phone number.
5. *Tell Grace.* Say what was removed and what was kept, and cite the rule that required it.

The five steps above all happen inside step 4 of Figure 80.1, which follows Grace's data from collection to erasure.

![Four numbered steps run left to right: collect Grace's name, phone and note; use them for the stated purpose; keep the record for a stated period; decide, when Grace asks for erasure. The decision splits into two rows. The visit row, kept 365 days, is erased whole and the log says erased. The invoice, kept 7 years for tax, loses the name and keeps the amount, and the log says kept: legal retention. The log never holds the name or the phone number.](../figures/part8/figure_80_1.svg)

**Figure 80.1.** Data has a life: collected, used, kept, then erased or archived with a reason. The same request to erase ends in two ways, because the invoice has a legal reason to stay and the visit does not. Source: section 80.4.

The same life applies to a copy. A copy in an export or a backup follows the same retention rule, and the steward must know it exists.

*Steps to check the invoice decision.*

1. Take the invoice's retention period, 2,555 days, and divide by 365: 7 years.
2. Compare with the visit row, 365 days, which is 1 year.
3. Until those 7 years are over, the tax rule keeps the invoice, and Grace's request removes only her name. After that the invoice goes too.

*Try it with.* A second patient, Daniel, asks for erasure 400 days after his visit. Say whether his visit row has already expired, and whether his invoice is kept.

### 80.5 Trade-offs in practice: Keep enough to serve, and no more

- *Collect more or collect less.* A new field might be useful one day. Each field is also a duty to protect, find and remove. Collect for a stated purpose today. Collect less when a field has no use you can name; choose to collect it only when a stated purpose needs it now.
- *Keep for long or short.* A long period helps analysis and disputes. It also lengthens the time an attacker can find old data. Choose the shortest period that meets the purpose and any rule. Keep data for a short period when no rule sets one; choose a longer one only when a law or a dispute window requires it.
- *Erase or anonymise.* Removing the person's fields keeps the row for counting. It works only if the remaining fields cannot identify the person. A rare diagnosis with a date and a village can do so.
- *Backups.* A backup cannot be edited row by row. Set a backup life shorter than the retention period, and re-apply the erasure when a backup is restored.
- *Ask or rely on another basis.* Consent can be withdrawn, so a system that depends on it must stop using the data when it is. If another basis applies, do not call it consent.

### 80.6 Common mistakes: Five ways a design loses track of personal data

- *No inventory.* You cannot erase, protect or report on data you cannot list. Write the inventory before the first release.
- *Personal data in logs.* A log line that holds a name or a phone number becomes a second copy no retention job reaches. Log an identifier and a reason.
- *Personal data in prompts and exports.* A prompt sent to a language model or a file sent to a partner leaves your control. Send the fewest fields, and record what was sent.
- *Keep for ever by default.* No end date means no shredding. Every kind of record needs a period and an action at its end.
- *Treating the law as a technical detail.* The four laws set duties that a design must meet. This book teaches the common ideas. It is not legal advice, so ask a lawyer about your own case.

### 80.7 The lab: Run a retention and erasure job and prove what remains

*Goal.* Remove what has expired or been erased, keep what a rule requires, and prove that the log holds no personal data.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch80_personal_data/retention.py`; run it from the repository root with `python -m labs.ch80_personal_data.retention`. It works on four rows in memory and makes no network call. The date is fixed at 18 December 2026 so the output is the same every time.

*Options.* `--today 2027-06-01` sets the date the job runs. `--erase u1,u4` names the subjects who asked for erasure (default `u2,u3`). `--visit-days 800` sets how many days a visit row is kept (default 365).

*Steps.*

1. Run the command above and read the counts and one line per row.
2. Find the row kept for a legal reason and see which field was removed from it.
3. Read the line that says whether personal data was found in the log.
4. Read `unlisted_fields` and see how a field missing from the inventory is reported.
5. On paper, name the data-protection law and the regulator for your country from Table 80.2, and note the as-of date and where you would check the official text.
6. Answer the exercises, then fill the inventory for a system of your own.

*Results to expect (from the lab).*

```text
before: 4 rows; after: 2 kept, 2 removed
r1 expired
r2 erased
r3 kept: legal retention (personal fields removed)
r4 kept: within retention
personal data found in log: none
unlisted fields: none
```

Table 80.3 gives the rule behind each line.

**Table 80.3.** Rows before and after the retention and erasure job

| Row | What it is | Rule | Result |
| --- | --- | --- | --- |
| r1 | Visit, 707 days old | Limit 365 days | Removed: expired |
| r2 | Visit, subject asked for erasure | Erasure request | Removed: erased |
| r3 | Invoice, subject asked for erasure | Seven-year tax rule | Kept; name removed, amount 5,000 kept |
| r4 | Visit, 17 days old | Within 365 days | Kept |

The two requests in the lab come from two people, one with a visit row and one with an invoice, so each row shows one half of Grace's case. The job never changes its input rows: it returns new lists and a report. The log scan looks for every field value and for any ten-digit number that looks like a phone number. A passing scan shows that this log is clean today. It does not show that every log, export and prompt in a real system is.

*When your result differs.* The lab has no random part and the date is fixed, so the lines must match exactly. If they differ, check that you used the default `--today`, `--erase` and `--visit-days`; if only r1 differs, check that its age is still 707 days.

### 80.8 Exercises and review questions: Recall the terms, run the job, change a rule

The answers are under Chapter 80 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is the difference between erasure and anonymisation?
2. Why does the lab log a row identifier and a reason, and never a field value?
3. Why must a system that relies on consent be able to stop using the data when consent is withdrawn?

*Apply*

4. Grace's invoice is kept and her visit row is removed. What would you tell her?
5. A nightly export copies the visit table to a spreadsheet. Which part of the inventory must change, and who is told? Also name the data-protection law of the country you work in, and say what you would check before relying on this book's table of laws.

*Extend the lab*

6. Run `python -m labs.ch80_personal_data.retention --visit-days 800`. What happens to row r1, and why?
7. Run it with `--erase u1,u2,u3,u4`. Which rows remain, and which rule keeps them?
8. Add a row with a field `shoe_size`. Write the test first, then decide whether to add the field to the inventory or stop collecting it.

*Diagnose*

9. A team replaces each phone number with a hash of the number and calls the visit table anonymous. Find the error.

*Interview question*

10. "A customer asks us to delete their account, but finance says we must keep the invoices. What do we delete, what do we keep and what do we tell the customer?"

*Write your own*

11. Pick one form your school, clinic or club fills in about people. List each field with its purpose, place, period and steward, strike out any field with no purpose, and draft the reply to one person who asks to be erased.

### 80.9 Design record: A retention schedule with a steward and an erasure rule

When the next patient writes in, the clerk should not have to decide alone. A retention schedule (template in Appendix A) has decided already: Table 80.4 gives each kind of record a period, a steward and an answer to an erasure request. The lab applies its first two rows, erasing r2 and keeping r3 without the name.

**Table 80.4.** Retention schedule for the clinic

| Record | Purpose | Kept for | Steward | At end of period | On an erasure request |
| --- | --- | --- | --- | --- | --- |
| Visit | Record the care given | 365 days | Clinical lead | Erase | Erase the whole row |
| Invoice | Show the charge, for tax | 2,555 days | Finance officer | Erase | Keep the row; remove the name |
| Log line | Show what the job did | 90 days | Platform lead | Erase | Holds no personal data, so nothing to remove |
| Export | Monthly report for the manager | 30 days | Clinic manager | Erase | Erase the subject's rows |

The 90 days for logs and 30 days for exports are choices made for this example, not figures from any law. Replace every period with one your own law or purpose supports, and put a real person's name under Steward.

### 80.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* A real system holds the same data in more places than the inventory says: caches, search indexes, analytics and backups. Run the inventory as a review, not a one-off, and treat a new data store as a change that needs the steward's approval. Many laws set a time limit for answering a request and a duty to report a breach to the regulator; find those in the primary text and put the dates in the runbook. Where one product serves several countries, work to the strictest rule, or keep the data in the country that requires it, and ask a lawyer which applies. Keep a decision record for each retention period (Chapter 78) so the reason survives staff changes.

*Review checklist.*

- Is every personal field in an inventory with a purpose, a place, a period and a steward?
- Does each kind of record have an action at the end of its period?
- Can you find and remove one person's data in every copy, including exports and backups?
- Does a log hold identifiers and reasons, and never field values?
- Are prompts and exports limited to the fields they need?
- Is each country's law named, with the date you checked it and a lawyer's name for questions?

*Failure stories.* In the lab, a log line that holds a name is found by the scan, and a field that nobody listed is reported only because the inventory exists to compare with. Without the inventory and the scan, both would pass unseen.

*Further reading.* Carter on separating the system of record from its copies; Taulli and others on data stewardship and data quality dimensions; and Rawat and Pathak on keeping personal data out of prompts and logs.

### 80.11 Summary: List it, limit it, erase it on time and log no values

- Make an inventory of personal data with a purpose, a place, a period and a steward for each field.
- Collect only what the purpose needs, and give every record an end date and an action.
- On an erasure request, remove what you may and keep what a rule requires, and say which is which.
- Keep personal data out of logs, prompts and exports, and test that it stays out.
- Name the law in each country you serve, check the primary text and ask a lawyer about your case.

## Chapter 81: Money that adds up

*Needs: Chapter 4 (a transaction happens fully or not at all), Chapter F5 (a database keeps records you can look up) and Chapter F10 (arithmetic and estimates). You will meet: double-entry, posting, reversal, ledger invariant, reconciliation, rounding rule, document number. Time: about 1.5 hours to read, 1 hour for the lab.*

![Under a mango tree a savings group gathers at a long table. The treasurer rubs out one line in an open ledger, leaving only an orange smudge among the written lines. At the other end three members look at the cash box, and one of them counts the notes.](../figures/illustrations/out/81.svg)

**Opening picture.** Rubbing out stands for deleting a typed line. The mistake is gone, and at month end nothing in the book says why the totals differ.

### 81.1 The problem: A savings group cannot say where 2,500 shillings went

A savings group collects 50,000 shillings from each member every month. It lends 200,000 shillings to one member and pays a 1,500 shilling mobile-money fee. The treasurer types a contribution as 5,000 instead of 50,000, notices, and deletes the line. At month end the mobile-money statement shows 2,500 shillings that the book does not. Nobody can say whether the line was deleted, never typed or typed twice. How can the group undo a mistake without hiding it, stop a retry from paying twice and check its book against the statement?

### 81.2 Learning goals: Post, reverse, retry and reconcile

By the end of this chapter you will be able to:

- post a transfer as balanced debit and credit entries;
- explain why a posting is reversed with a new entry and never by deleting;
- make a posting call safe to retry with an idempotency key;
- reconcile a ledger against a statement and find the line that differs;
- state a rounding rule and issue document numbers from a counter that never resets.

### 81.3 Core ideas: Every line has two sides and nothing is torn out

Think of a cashbook where every line is two-sided: money leaves one place and arrives in another. A wrong line is crossed out by a correcting line below it, never torn out. A page with torn-out lines cannot be trusted, because nobody can tell what was there.

**Double-entry.** A way of recording money in which every movement is written twice, as an amount taken from one account and the same amount put into another. Taking is a credit and putting is a debit, so that the two always match. This book writes a debit as a positive amount and a credit as a negative one.

**Posting.** One balanced group of entries written to the ledger at one time, with a key that names it. A posting is added and never changed. A contribution of 50,000 shillings is one posting with two entries.

**Ledger invariant.** The rule that must be true after every posting, reversal and retry: the debits and the credits of the whole ledger are equal, and so are those of each posting. If it fails, the code has a bug and must stop, not carry on.

Money is an integer in minor units. In this book that means whole shillings, never a floating-point number, because a computer's floating-point numbers cannot hold some amounts exactly and the errors add up. Table 81.1 shows one transfer as a posting.

**Table 81.1.** One transfer as balanced debit and credit entries

| Posting | Account | Debit (+) | Credit (−) |
| --- | --- | --- | --- |
| m-01 | cash | 50,000 | |
| m-01 | contributions | | 50,000 |
| Total | | 50,000 | 50,000 |

**Reversal.** A new posting that has the opposite entries of an earlier one, so that the two cancel. The original stays and the reversal points to it. A reversal cannot itself be reversed, because that would hide the trail in a loop. To correct the amount, reverse the wrong posting and post the right one.

A posting call can be sent twice: a phone loses signal, the client retries and the server cannot tell. An idempotency key (Chapter 6) lets it tell. The caller sends the same key with each try; the ledger stores the first posting under that key and, on a repeat, returns it and adds nothing. A used key that arrives with different entries is an error, and the ledger refuses it. Figure 81.1 shows a reversal and a retry side by side on the same posting.

![Two panels. Left, a reversal: posting m-01 debits cash 50,000 and credits contributions 50,000. Below it, posting m-01-rev has the opposite entries, contributions debited and cash credited, and an arrow points back to m-01, which stays. Right, a retry: 1, a phone sends key m-01 and the ledger stores the posting; 2, the reply is lost; 3, the phone sends the same key again; 4, the ledger returns the first posting and adds nothing.](../figures/part8/figure_81_1.svg)

**Figure 81.1.** A reversal adds a new posting and a retry with the same key adds nothing. Nothing is rubbed out in either panel: the first posting stays where it was written. Source: section 81.3.

**Reconciliation.** Matching the ledger line by line against an outside record, such as a mobile-money statement, and listing every line that is missing from one side or differs in amount. The ledger and the statement are two witnesses to the same facts. A line one holds and the other lacks is a question to answer, not an error to bury.

*Takeaway.* Write every movement twice, never change or delete a posting, correct by reversal, let a key make retries safe, and match the ledger against the outside record.

### 81.4 Worked example: Post the savings group's month and share a fee

Work through the month in order.

1. *Post each event.* The first member's contribution is `m-01`: debit cash 50,000, credit contributions 50,000. The second is `m-02`. The loan is `m-03`: debit loans 200,000, credit cash 200,000. The fee is `m-04`: debit fees 1,500, credit cash 1,500. Each posting sums to zero.
2. *Post the mistake.* The treasurer posts `m-05` with 5,000 instead of 50,000. It cannot be edited.
3. *Reverse it.* Post `m-05-rev` with the opposite entries and a pointer to `m-05`. Both stay in the ledger; together they add nothing. Then post the correct contribution as `m-06`.
4. *Retry safely.* The app sends `m-03` again after a timeout. The ledger finds the key, returns the first posting and adds none.
5. *Check the invariant.* Total debits equal total credits. The cash balance is 50,000 + 50,000 − 200,000 − 1,500 + 50,000 = −51,500. Real cash cannot fall below zero: the month starts from an opening balance that this example leaves out. The figure says only that 51,500 more went out this month than came in.
6. *Reconcile.* Match the ledger's cash lines by reference against the statement. Every line matches except `m-07`: the statement shows 2,500 and the ledger has nothing.

The group now shares the 1,500 shilling fee over three members. The shares must add back to the fee, and 1,500 divides evenly into 500 each. An amount that does not divide evenly needs a rule for the left-over shilling. Table 81.2 splits 1,000 shillings three ways with the rule used in the lab.

**Table 81.2.** Rounding a split of 1,000 shillings three ways

| Share | Calculation | Amount |
| --- | --- | --- |
| First | 333 plus the spare shilling | 334 |
| Second | 333 | 333 |
| Third | 333 | 333 |
| Total | | 1,000 |

**Rounding rule.** A stated, written rule for the part that does not divide evenly. This one says: give every share the whole part, and give each leftover shilling to the first shares in order. A second rule in the lab halves a number to the nearest whole, and sends a tie to the even neighbour: 1 divided by 2 is 0, 3 divided by 2 is 2, 5 divided by 2 is 2 and 7 divided by 2 is 4. Without a stated rule, two parts of a system round differently and the books drift.

*Steps to check the cash balance.*

1. Add the money in: 50,000 + 50,000 + 50,000 = 150,000.
2. Add the money out: 200,000 + 1,500 = 201,500.
3. Subtract: 150,000 − 201,500 = −51,500, the balance the lab prints.

*Try it with.* The group adds a second fee of 1,000 shillings, posted as debit fees and credit cash. What is the new cash balance, and does the ledger still balance?

**Document number.** The number printed on an invoice, receipt or similar document, taken from one counter for its type that never resets and leaves no gap. A voided number stays on record and is never reused. Issue it inside the same transaction that saves the document.

### 81.5 Trade-offs in practice: Strictness costs a little and saves the audit

- *Reverse or edit.* Editing is shorter to code and leaves no trail. A reversal costs one more row and keeps every state the books have been in. Reverse the entry when anyone may later audit the books; choose an edit only for a draft that has not been posted.
- *One posting or two calls.* Writing both sides as one posting keeps them from ever being out of step. Two separate writes can fail half way.
- *Key per call or per business event.* A key for each business event, such as a member's contribution for a month, stops a double payment even if the client builds a new request. A key made fresh for each try does nothing.
- *Reconcile daily or monthly.* A daily check finds a 2,500 shilling gap while people still remember it. A monthly check finds it after the trail has gone cold. Reconcile daily when many payments arrive each day; choose monthly only when the statement itself comes once a month.
- *Round at the end or at each step.* Rounding each step can drift away from the total. Fix the rule, apply it where the total is split and test it on ties.

### 81.6 Common mistakes: Five ways money stops adding up

- *Deleting a wrong line.* The trail is gone and the statement will not match. Reverse it.
- *A floating-point number for money.* A value like 0.1 has no exact form in binary, so sums drift. Hold whole minor units.
- *A retry that posts twice.* Without a stored key, a timeout and a second tap move the money twice.
- *A gap in document numbers.* Numbers made with a count of existing rows plus one reuse a number after a delete and leave a gap after a rollback. Issue them from one counter, inside the same transaction as the document.
- *Reconciling by eye.* A person scanning two lists misses a line. Match by reference in code and list the differences.

### 81.7 The lab: Post, reverse and reconcile a savings group's month

*Goal.* Post a month, reverse the wrong posting, retry one safely and find the planted mismatch.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch81_money/money.py`; run it from the repository root with `python -m labs.ch81_money.money`. It keeps the ledger in memory, makes no network call and prints the same output every time.

*Options.* `--total 1000` and `--ways 3` set the amount to split and the number of shares (defaults 1,000 and 3). `--clean` drops the planted statement line `m-07`. `--retry` posts `m-03` a second time with the same key.

*Steps.*

1. Run the command above and read the counts, the invariant line and the cash balance.
2. Run it with `--retry` and see that the number of postings does not change.
3. Run it with `--clean` and see that the mismatch line goes.
4. Run it with `--total 10 --ways 4` and check that the shares add to 10.
5. On paper, post a transfer of 20,000 shillings from cash to savings as balanced debit and credit entries, and check that the entries sum to zero.
6. Answer the exercises, then fill the posting rules for a system of your own.

*Results to expect (from the lab).*

```text
postings: 7 | invariant holds: True
cash balance: -51500
mismatch: m-07 missing in ledger ledger None statement 2500
split 1000 3 ways: [334, 333, 333]
ties to even: [0, 2, 2, 4]
```

Table 81.3 pairs every cash line; only `m-07` has no partner.

**Table 81.3.** Reconciliation of the ledger against the statement

| Reference | Ledger | Statement | Result |
| --- | --- | --- | --- |
| m-01 | 50,000 | 50,000 | Match |
| m-02 | 50,000 | 50,000 | Match |
| m-03 | −200,000 | −200,000 | Match |
| m-04 | −1,500 | −1,500 | Match |
| m-05 and m-05-rev | 0 | none | Nets to nothing, so it drops out |
| m-06 | 50,000 | 50,000 | Match |
| m-07 | none | 2,500 | Missing in the ledger |

The lab holds seven postings: six real ones and the reversal. The original `m-05` stays beside `m-05-rev`. The match is by reference and the result is sorted, so the same input gives the same list every time. A clean reconciliation shows that this ledger and this statement agree. It does not show that the statement itself is right.

*When your result differs.* The lab has no random part, so the output must match exactly. If it differs, check that you ran it from the repository root with the default options; if only the mismatch line differs, check that you did not pass `--clean`.

*Limits of the lab.* The ledger lives in memory and has one writer. A real ledger has many writers, a database constraint on the key and statements that arrive late in another format.

### 81.8 Exercises and review questions: Recall the terms, run the ledger, change a rule

The answers are under Chapter 81 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Why does every posting sum to zero?
2. What is the difference between a reversal and an edit?
3. What does the ledger return when a posting arrives with a key it has seen?

*Apply*

4. A member pays 30,000 shillings. Write the posting and say which account is debited.
5. The statement shows a line of 2,500 shillings that the ledger lacks. Name two possible causes and the first check for each.

*Extend the lab*

6. Run `python -m labs.ch81_money.money --retry`. How many postings are there, and why?
7. Run it with `--clean`. What does the reconciliation print?
8. Run it with `--total 1000 --ways 7`. List the shares and show that they add to 1,000.

*Diagnose*

9. An engineer finds a wrong amount in a posted entry, edits the amount in place and says the books are now right. Find the error.

*Interview question*

10. A school holds each pupil's fee balance, and the bank holds a copy from the last payment file. On Monday the school's ledger shows 120,000 shillings owed for pupil `p-17` and the bank shows 90,000. Say which is the source of record, name two causes of the drift and write the check that finds every pupil whose two balances differ.
11. "A payment call timed out and the client sent it again. How do you make sure the customer is not charged twice, and how would you find out afterwards if they were?"

*Write your own*

12. Take one week of takings and payments from a stall, a club or your own pocket, with names left out. Post each as balanced debits and credits, compare the cash balance with the money you count, and list every difference with its cause.

### 81.9 Design record: A posting contract for each kind of posting

Two treasurers must post the same event in the same way. The posting contract in Table 81.4 (template in Appendix A) fixes the entries, the key, the way back and the person allowed for each kind. The key column is what holds the lab at seven postings when `m-03` is sent twice.

**Table 81.4.** Posting rules for the savings group

| Posting kind | Entries | Idempotency key | Reversed by | Who may post |
| --- | --- | --- | --- | --- |
| Contribution | Debit cash, credit contributions | Member and month | A reversal, then a new posting | Treasurer |
| Loan | Debit loans, credit cash | Loan number | A reversal | Treasurer, with chair's approval |
| Fee | Debit fees, credit cash | Fee kind and month | A reversal | Treasurer |
| Reversal | The opposite of the original | The original's key plus a suffix | Not reversible | Treasurer |

Each document, such as a receipt, takes its number from one counter for its type. A void stays on record and leaves no gap. The kinds and keys are this group's choices. A group that collects weekly must change the contribution key to member and week, or the second week's payment will be taken for a repeat.

### 81.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* A real ledger sits in a database, where the idempotency key carries a unique constraint and the posting and its entries are written in one transaction (Chapter 4). Contiguous document numbers come from a counter row locked inside that transaction, never from a count of rows plus one, which breaks under two writers. Statements arrive late and in other formats, so reconciliation needs a clear owner and a daily job. Payments that cross several services need an undo for each step (Chapter 88). Currencies other than shillings need their own minor unit and rate rules; keep each currency in its own accounts.

*Review checklist.*

- Is every amount an integer in minor units?
- Does every posting sum to zero, and does a test prove the ledger invariant?
- Is a wrong posting reversed, never edited or deleted?
- Does a retry with the same key add nothing?
- Is the rounding rule written down and tested on ties?
- Are document numbers contiguous per type, with voids kept?
- Does a reconciliation run on a schedule and have an owner?

*Failure stories.* In the lab, the wrong contribution is crossed out by a reversal, so the books stay balanced and the trail stays whole. The 2,500 shilling gap is found only because the ledger and the statement are matched by reference.

*Further reading.* Bellemare on compensating postings and idempotent calls; Rawat and Pathak on idempotent tool calls; and Dennis and others on design by contract, with its preconditions and invariants.

### 81.11 Summary: Two sides, no deletes, safe retries and a match

- Record every movement as a balanced posting, with money as integers in minor units.
- Correct a mistake with a reversal that points to the original; never edit or delete.
- Give each posting call an idempotency key so a retry adds nothing.
- State the rounding rule and test it on ties.
- Reconcile against the outside record by reference and list every difference.

## Chapter 82: Many customers, one system

*Needs: Chapter 14 (a cache keeps copies of recent answers), Chapter 81 (document numbers from one counter) and Chapter F5 (a database keeps records you can look up). You will meet: tenant, tenant context, tenancy model, noisy neighbour, entitlement. Time: about 1.5 hours to read, 1 hour for the lab.*

![A head teacher sits at her desk and stares, surprised, at a computer screen filled with small portraits of pupils in orange uniforms. Through the window behind the desk, the pupils of her own school stand in the yard in pale blue shirts.](../figures/illustrations/out/82.svg)

**Opening picture.** Her own pupils wear pale blue. The list on her screen is right in every detail, but it belongs to another school.

### 82.1 The problem: School B opens the results page and sees School A's pupils

A company sells one results system to many schools. The code is shared, the servers are shared and the database is shared. A head teacher at School B opens the pupil list and sees the names of pupils from School A. The database was right: every query filtered by school. The fault was a cache that stored the list under the name `pupil_list`, so the first school to ask filled it and the next school was served that copy. How can the schools share one system without seeing each other's data, slowing each other down or taking each other's document numbers?

### 82.2 Learning goals: Carry the tenant everywhere, test the wall, choose a model

By the end of this chapter you will be able to:

- name the places where the tenant must travel with a request;
- write a cache key that cannot be shared between customers;
- run an isolation test on every read path and read its result;
- limit each customer separately so one cannot starve the rest;
- choose between three tenancy models for a given customer.

### 82.3 Core ideas: One building, many flats, and a lock on every door

Think of a block of flats. The roof, the lift and the water tank are shared, and each flat has its own door. A flat with no lock is still in the same block as the others, but anyone can walk in.

**Tenant.** One customer of a shared system, such as one school, together with its own users and data. Two tenants share the code and the machines and must never share each other's data.

**Tenant context.** The identity of the tenant for the request in hand, set once at the door and carried to every read, write, cache, background job and export. A path that runs without it must fail, not guess.

Figure 82.1 shows the four reads the tenant must reach: query, cache, job and export.

![A user signs in and the tenant context, school_a, is set once at the door. The same school_a tag then travels to four reads in order: 1, the query, where it is the filter; 2, the cache, where it is part of the key, school_a:pupil_list; 3, the background job, where it is in the payload; 4, the export, where it sets the scope. Last, a path that arrives with the tag missing fails and does not guess.](../figures/part8/figure_82_1.svg)

**Figure 82.1.** The tenant identifier must travel with every request or the boundary leaks. Follow the tag through the four reads; the path that arrives without it is refused. Source: section 82.3.

A cache is the place the context is most often lost, because a cache key is only a string. A key such as `pupil_list` describes the list but not whose it is. The key must carry the tenant, as in `school_a:pupil_list`. A background job and an export lose it for a different reason: they run later, outside the request, so the tenant has to be handed to them with the work.

**Tenancy model.** The way a shared system keeps the data of its tenants apart. Table 82.1 sets out the three this chapter uses.

**Table 82.1.** Three tenancy models compared

| Model | How data is kept apart | Wall | Cost and effort |
| --- | --- | --- | --- |
| Shared tables | One set of tables, a tenant column on every row | Weakest: one missing filter leaks | Lowest |
| Separate schemas | One database, one schema for each tenant | Middle | Middle |
| Separate databases | One database for each tenant | Strongest | Highest |

**Noisy neighbour.** A tenant that uses so much of a shared resource that the others slow down or fail. The cure is a limit for each tenant, counted apart, so that one tenant's burst uses up that tenant's allowance and nobody else's.

**Entitlement.** What one tenant's plan allows it to use or see. A tax portal with a free tier and a paid tier checks the entitlement on the server for every request, never only by hiding a button. It also filters the rows or features it returns by the tenant's tier. Table 82.2 shows the rule.

**Table 82.2.** Rights filtering by tier in a tax portal

| Action | Free tier | Paid tier | Where it is checked |
| --- | --- | --- | --- |
| File one personal return | Allowed | Allowed | Server, on every request |
| File for 50 employees at once | Refused | Allowed | Server, on every request |
| Download the filing history | Last year only | All years | Query filter by tier |

Chapter 81 gave each document type one counter that never resets. In a shared system the counter is kept for each tenant and each type, so School A's report numbers and School B's start from 1 independently.

*Takeaway.* Set the tenant once at the door and carry it into every query, cache key, job and export, limit each tenant apart, and pick the wall that the customer's risk pays for.

### 82.4 Worked example: Find how School B saw School A's pupils

Work through the leak in order.

1. *Trace the request.* School A opens the pupil list. The system reads the database with the filter `tenant = school_a` and stores the answer in the cache under the key `pupil_list`.
2. *Trace the leak.* School B opens the same page. The system looks up `pupil_list`, finds School A's copy and returns it. The database is never asked, so its filter never runs.
3. *Name the cause.* The key did not carry the tenant, so it was the same for every school. The cache is the second of the four reads in Figure 82.1.
4. *Fix it.* Build the key from the tenant and the name: `school_a:pupil_list`. Two tenants now have two entries.
5. *Prove it.* Warm each read path as one school, then read it as the other, and check that every row returned belongs to the second school. Run this for the query, the cache, the job and the export, and in both directions.
6. *Keep the proof.* Put the test in the suite so that the next new read path is tested the day it is added.

The test finds the leak only on the paths it covers. A new path that nobody adds to the test can still leak.

*Steps to check the fix.*

1. Build the key for School A: `school_a:pupil_list`.
2. Build the key for School B: `school_b:pupil_list`.
3. The two strings differ, so the cache holds two entries and School B's lookup cannot find School A's copy.

*Try it with.* A third school, School C, opens the pupil list. Write its cache key and say how many entries the cache holds after all three schools have asked.

### 82.5 Trade-offs in practice: A stronger wall costs money and effort

- *Shared tables or separate databases.* Shared tables are cheapest to run and easiest to change for everyone at once, and they depend on every query carrying the filter. Separate databases make a missing filter harmless and cost far more to run, upgrade and back up. Choose shared tables when customers are many and small; choose separate databases when one customer's rules or risk demand a hard wall.
- *Filter in each query or in one place.* A filter written in every query is easy to forget once. A filter applied in one shared data layer is forgotten once for everyone, so it is tested more and missed less.
- *One limit or a limit for each tenant.* One shared limit lets one tenant use all of it. A limit for each tenant protects the rest and needs the context at the door. Choose a limit for each when one tenant's burst could starve the rest; choose one shared limit only when there is a single tenant.
- *Cache shared or keyed.* A shared cache is simple and leaks. A keyed cache holds a copy for each tenant and uses more memory.
- *One model or a mix.* Most customers fit shared tables. A bank or a hospital may need its own database. Offering both costs a second way of working to maintain.

### 82.6 Common mistakes: Five ways one customer reaches another

- *A cache key without the tenant.* Whoever asks first fills the entry for everybody.
- *A background job with no tenant.* It runs outside the request and either fails or reads every tenant's rows.
- *An export that trusts a parameter.* If the tenant comes from a value the user can change, a user can ask for another tenant's file. Take it from the signed-in session.
- *One limit for everyone.* A single busy tenant spends the allowance, and the quiet ones are refused.
- *Testing only the main path.* The page works for each school and the export, which nobody tested, still leaks.

### 82.7 The lab: Leak one school's data to another, then prove the fix

*Goal.* See the leak on the cache path, prove the fix with an isolation test on every read path, and watch a limit and the numbers work for each tenant.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch82_tenancy/tenancy.py`; run it from the repository root with `python -m labs.ch82_tenancy.tenancy`. It keeps four pupils of two schools in memory, makes no network call and prints the same output every time.

*Options.* `--build leaky`, `--build fixed` or `--build both` chooses what to test (default both). `--limit 3` sets the calls each tenant may make and `--calls 5` the calls the noisy tenant tries (defaults 3 and 5). `--customers 500` and `--high-risk` set the inputs to the model advice (defaults 500 and normal risk).

*Steps.*

1. Run the command above and read both builds' failure lines.
2. Run it with `--build leaky` and find the one path that fails.
3. Run it with `--limit 2 --calls 4` and see where the noisy tenant is stopped and whether the quiet tenant is.
4. Run it with `--customers 30 --high-risk` and read the advice.
5. Answer the exercises, then fill the tenancy decision for a system of your own.

*Results to expect (from the lab).*

```text
leaky build: 1 isolation failure(s) cache: school_b saw rows of ['school_a']
fixed build: 0 isolation failure(s)
noisy tenant: [True, True, True, False, False] | quiet tenant: True
numbers: [1, 2, 3] [1, 2]
advice for 500 customers, normal risk: shared tables
```

Table 82.3 gives the result for each read path.

**Table 82.3.** Isolation test results before and after the fix

| Read path | Leaky build | Fixed build |
| --- | --- | --- |
| Query | Passes | Passes |
| Cache | Fails: School B saw rows of School A | Passes |
| Job | Passes | Passes |
| Export | Passes | Passes |

Only the cache fails, because the query, the job and the export all filter by the tenant when they read. The test warms each path as one school and reads it as the other, in both directions, so the result is the same on every run. A pass shows that these four paths keep the schools apart. It does not show that no path leaks.

*When your result differs.* The lab has no random part, so the output must match exactly. If it differs, check that you ran it from the repository root with the default `--limit 3 --calls 5` and `--customers 500`; if only the leak line differs, check that the build is `leaky`.

### 82.8 Exercises and review questions: Recall the terms, run the lab, change the rule

The answers are under Chapter 82 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is a tenant, and what must two tenants never share?
2. Why can the cache leak when the database filter is correct?
3. What does a noisy neighbour do, and what stops it?

*Apply*

4. A job that sends each school its weekly report runs at night. Where does it get the tenant, and what should it do if it has none?
5. A school downloads its export from the link `export?school=school_b`. What is wrong if the user can edit that value?

*Extend the lab*

6. Run `python -m labs.ch82_tenancy.tenancy --build leaky`. Which path fails, and why only that one?
7. Run it with `--limit 2 --calls 4`. List the noisy tenant's results and say what the quiet tenant gets.
8. Run it with `--customers 30 --high-risk`. What is the advice, and which input decided it?

*Diagnose*

9. A team adds the school filter to every database query, tests it and says no school can see another's data. Find the error.

*Interview question*

10. "Your system serves 200 companies from one database. How would you make sure one can never see another's data, and how would you check that you were right?"

*Write your own*

11. Find something several groups share at your church, school or market, such as a photocopier or a store room. Name the tenants, say where one could see or starve another, then set one limit in numbers and one test of the separation.

### 82.9 Design record: A tenancy decision for the system you design

A school that asks "who else can see our marks?" deserves a written answer. Table 82.4 is that tenancy decision (template in Appendix A): shared tables for 500 schools, a separate database for a school that asks for one, and a check beside each choice. The lab's fixed build, with no isolation failures, backs the rows on keys, jobs and exports.

**Table 82.4.** Tenancy decision for the school results system

| Question | Decision | Check |
| --- | --- | --- |
| Which model? | Shared tables, with a separate database for a school that asks for one | Advice rule in the lab |
| Where is the tenant set? | At sign-in, from the session, never from a value in the request | Review of the entry points |
| Cache keys | Tenant name first, then the item | Isolation test on the cache path |
| Jobs and exports | The tenant is handed in with the work | Isolation test on both |
| Limits | A calls limit for each tenant | Noisy-tenant run in the lab |
| Document numbers | A counter for each tenant and type, with no reset | Numbers run in the lab |

Shared tables suit this example because the schools are many and small. If you serve a few customers with a high risk, start from the lab's advice for `--customers 30 --high-risk`, and set each limit from measured use.

### 82.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* In a shared database, row-level security lets the database itself refuse rows that belong to another tenant, so a forgotten filter in code does not leak. Logs, metrics and error reports also carry data, so they need the tenant label and the same care over what they hold. A tenant that leaves must have its data exported and erased, which is easy in separate databases and harder in shared tables. Limits are usually counted over a window of time, not forever as the lab does. Moving a large tenant from shared tables to its own database is a planned migration, so the code should reach data through one layer that can change.

*Review checklist.*

- Is the tenant set once, from the session, and carried to every path?
- Does every cache key include the tenant?
- Do jobs and exports receive the tenant with the work?
- Is there an isolation test on every read path, in both directions?
- Is each tenant limited separately?
- Are document numbers counted for each tenant and type?
- Is the model chosen written down with the reason?

*Failure stories.* In the lab, the leaky build passes on the query, the job and the export and fails on the cache path alone. A team that tested only the database filter would have shipped it.

*Further reading.* Bezemer and Zaidman on multi-tenant software and its isolation; Krebs and others on performance isolation between tenants; and Dennis and others on design by contract, which states what each path must guarantee.

### 82.11 Summary: Carry the tenant, test the wall, limit each customer

- Set the tenant once and carry it to every read, cache, job and export.
- Put the tenant in every cache key.
- Test every read path as each tenant, after the other has used it.
- Limit each tenant separately so one cannot starve the others.
- Choose the tenancy model by customers and risk, and write the reason down.

## Chapter 83: Running a live system

*Needs: Chapter 8 (a trace shows where a request spent its time), Chapter 11 (a fault-tolerant system plans for failure) and Chapter 64 (a monitor raises an alert when a reading crosses a line). You will meet: service-level objective, runbook, incident commander, post-incident review, rollback, schema migration, change management. Time: about 1.5 hours to read, 1 hour for the lab.*

![A server room at night, with a moon in the window and a clock at two. Six worried engineers in everyday clothes crowd round one orange machine. Five reach for its front and top at once, the sixth holds its cable, and nobody is looking at anyone else.](../figures/illustrations/out/83.svg)

**Opening picture.** Six engineers, one failing machine, and nobody in charge. Some of them press its buttons at the same moment, and nobody notices.

### 83.1 The problem: The payment API fails at 2 a.m. and nobody knows who is in charge

A mobile-money company runs a payment API. At two in the morning a bad release makes one request in three fail. An alert wakes six engineers. All six start looking at logs, two restart servers at the same time, nobody tells the support desk, and the fault lasts almost two hours. The code was not the main problem. The team had no agreed target, no written steps and no named lead. What should be ready before the next bad release, and who should do what when the alert fires?

### 83.2 Learning goals: Set a target, write the steps, run the response, learn after

By the end of this chapter you will be able to:

- set a service-level objective and work out the error budget it leaves;
- write an alert that fires on what users feel, not on every cause;
- write a runbook that another person can follow at 3 a.m.;
- run an incident with named roles and write a review that blames no one;
- plan a rollback and a safe schema migration, and manage a change with the people it affects.

### 83.3 Core ideas: A target, a checklist, a named lead and a note afterwards

Think of a hospital ward round. There is a standard checklist, one named lead, and a note written afterwards so that the next shift learns from this one. A live system needs the same three things, and a target that says how much failure is too much.

**Service-level objective.** A target for how well a service must work, stated as a share of good minutes or good requests over a period, such as 99.5% of requests succeed each month. The share that may fail is the error budget from Chapter 74: 0.5% here. While budget remains, the team may ship changes. When it runs out, reliability work comes first.

An alert should fire on a symptom a user feels, such as the error rate, and not on a cause such as high CPU. Many causes never hurt a user, and a new cause will not be on the list. Figure 83.1 puts a response in order and gives each role its own lane.

![Time runs from left to right in five numbered steps across four lanes, one for each role. 1, an alert fires on a symptom users feel. 2, an incident commander is named. 3, the roles are split: a communicator, a scribe and a fixer. 4, during the incident the commander decides what is tried next, the communicator updates the status page, the scribe writes the timeline and the fixer follows the runbook and rolls back if needed. 5, after recovery all four join a review that blames no one.](../figures/part8/figure_83_1.svg)

**Figure 83.1.** A named lead, a communicator, a scribe and a fixer stop everyone fixing and nobody talking. Read down the fourth step to see four people busy with four different jobs. Source: section 83.3.

**Runbook.** A written list of steps for one known kind of failure, in the order to do them, short enough to follow when tired. Each step says what to check or do, so that the person on call does not have to think of it under pressure.

**Status page.** A page, kept apart from the system it reports on, where users read what is broken, since when and when the next update will come. The communicator writes it, so that users do not flood the support line. If it ran on the failed system it would fail with it.

**Incident commander.** The one person who runs an incident: who decides what is tried next, who tells the users, and when it is over. The commander does not fix the fault; a fixer does that by following the runbook. Two other roles help: a communicator who keeps users and colleagues informed, and a scribe who writes the timeline as it happens.

**Post-incident review.** A written account, made after recovery, of what happened, in time order, what made it worse or better and what will change, each change with an owner and a date. It describes the system and the steps, not a guilty person. A review that names a culprit teaches people to hide the next fault.

**Rollback.** Putting the previous working version back in place of the new one. It is the fastest fix for a bad release, so it should be practised and planned before it is needed.

**Schema migration.** A change to the shape of a database, such as a new column, made while the system is running. A safe one goes in small steps so that old and new code both work at every step: add the new column, write to both, copy the old data across, read from the new column, and only then drop the old one.

**Change management.** Telling the people a change touches, agreeing when it happens, and having a way back. It is what turns a change in a company from a surprise into a plan. A conversion from an old system to a new one needs it most, whether the strategy is to switch on one day, to run both for a while or to move a group at a time.

*Takeaway.* Set a target as a share of good requests, alert on what users feel, name one commander, follow the runbook, roll back fast, and write a review that blames the system, not a person.

### 83.4 Worked example: How much failure does 99.5% allow?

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

### 83.5 Trade-offs in practice: Every safeguard costs attention or speed

- *A tight target or a loose one.* A tight target leaves little budget and slows releases. A loose one lets users suffer before anyone acts. Choose a tight target when users lose money or safety for each bad minute; choose a loose target when a short outage costs little.
- *Alert on symptoms or on causes.* Symptom alerts are few, and each one means a user is affected. Cause alerts catch some faults earlier and wake people for faults that do no harm. Alert on the symptom when a person is paged at night; add a cause alert only for a fault that is certain to reach users later.
- *A short alert window or a long one.* A short window finds a fault sooner and fires on noise. A long window is calm and slow.
- *Rollback or fix forward.* Rolling back is fast and safe when the old version still works. A fix forward is needed when the data has already changed shape.
- *Big-bang or phased conversion.* Switching everyone at once is quick and risks everyone. A phased move costs longer and risks one group at a time.

### 83.6 Common mistakes: Five ways a live system hurts the people running it

- *No target.* Without a number, every failure is an argument about whether it matters.
- *Alerts on everything.* People stop reading them, and the one that matters is missed.
- *A runbook nobody has run.* It is out of date on the day it is needed.
- *Everyone fixing, nobody leading.* Two people make opposite changes and nobody tells the users.
- *A review that finds a person.* The lesson is lost, and the next fault is hidden.

### 83.7 The lab: Run a simulated incident with a runbook and write the review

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

### 83.8 Exercises and review questions: Recall the terms, run the lab, change the target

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

### 83.9 Design record: A runbook and review for the system you design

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

### 83.10 Notes for practitioners: What production adds to this chapter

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

### 83.11 Summary: Set the target, write the steps, name the lead, learn after

- Set a service-level objective and work out the budget it leaves.
- Alert on the symptom a user feels.
- Write the runbook, and run it before the night you need it.
- Name one incident commander, and write a review that blames no one.
- Make every release reversible, and change a schema in small steps.

## Chapter 84: Testing a design

*Needs: Chapter 77 (a fit criterion gives a number a test can check), Chapter 78 (a design traces back to the need it serves) and Chapter F9 (a test runs part of the code and checks the answer against a known value). You will meet: risk-based testing, test layer, stub, driver, independent expected value, stress test, volume test, golden set, test plan, test report. Time: about 1.5 hours to read, 1 hour for the lab.*

![A shop assistant behind a wide counter puts a finger on the last of ten bars of soap, set out in two rows of five. Beside them lies a group of nine bars. The customer who is buying the ten watches the count.](../figures/illustrations/out/84.svg)

**Opening picture.** Nine bars earn no discount; ten should. Everything turns on the tenth bar, and that is the one nobody thought to test.

### 84.1 The problem: Every test passes and the shop still gives the wrong discount

A shop gives a tenth off any order of ten or more items. The suite has three tests and all three pass. Yet a customer who buys exactly ten items pays full price, and the shop learns of it from a complaint. The tests were not wrong. They were all chosen by whoever found them easiest to write, and none sits on the line where the rule changes. Which tests would have found the faults that hurt most?

### 84.2 Learning goals: Rank the risks, pick the layer, check by hand, plan and report

By the end of this chapter you will be able to:

- rank what could go wrong by how bad it is and how likely it is, and test the worst first;
- choose the layer where each test can see the fault cheaply;
- work out an expected value by a method that does not call the code under test;
- run a load test and tell a stress test from a volume test;
- write a test plan and a test report, and check unpredictable output against a golden set.

### 84.3 Core ideas: Test what would hurt most, at the cheapest layer that can see it

Think of a pilot's pre-flight check. The pilot does not tick the easy items first. The checks follow what would hurt most if it failed: fuel, controls, brakes. A test effort should follow the same order.

**Risk-based testing.** Choosing and ordering tests by the risk of each failure, which is how bad it would be multiplied by how likely it is, so that the strongest tests go to the worst risks. Table 84.1 ranks four risks of the shop, each scored from 1 to 5 for impact and for likelihood.

**Table 84.1.** Risk table for the shop: what could go wrong, how bad, which test

| Risk | Impact | Likelihood | Score | Test |
| --- | --- | --- | --- | --- |
| Boundary discount wrong | 4 | 4 | 16 | Tests at 9, 10 and 11 items |
| Checkout slow at peak | 4 | 3 | 12 | Seeded load test |
| Price field changes type | 5 | 2 | 10 | Schema compatibility check |
| Receipt wording wrong | 1 | 3 | 3 | Text check |

The scores are judgements made for this example, not measurements.

**Test layer.** One of the three levels at which a test can run: a unit test checks one function alone, an integration test checks that two parts work together, and an end-to-end test drives the whole system as a user would. Figure 84.1 shows how much of the shop each layer covers.

![A shop's order path runs left to right: the customer's phone, the checkout, which holds the discount function, the price service and the store of prices. Three spans below show what each test layer covers. The end-to-end test, highest, spans the whole path and catches a slow checkout at peak. The integration test spans the checkout and the price service and catches a price that changes type. The unit test, lowest, spans the discount function alone and catches a wrong discount at 10 items. An arrow at the side runs from slow and wide at the top to fast and narrow at the bottom.](../figures/part8/figure_84_1.svg)

**Figure 84.1.** Low layers are fast and narrow; high layers are slow and wide. Each layer catches a fault that the others would miss or would find later. Source: section 84.3.

A boundary fault in one function is cheapest to catch in a unit test. A mismatch between two services needs an integration test, because neither service shows it alone. A slow checkout needs an end-to-end test, because the delay may sit anywhere on the path. Tests also come from the design itself: each step of a use-case flow gives a case, and each precondition and postcondition of a contract gives a check, as in Chapter 6.

**Independent expected value.** The right answer for a test, worked out by a method other than the code under test. If the test calls the same function to get its expected value, a bug in that function is copied into the answer and the test always passes. The same holds when a tool wrote the tests: check its expected values by hand.

**Stress test.** A test that raises the number of users or the request rate past the design limit, to see how the system fails and whether it recovers.

**Volume test.** A test that raises the amount of stored data, to see what slows down or breaks as tables and files grow, with the user count held steady.

**Golden set.** A fixed list of questions, each with properties the answer must have and must not have, used to check output that is not exactly the same each time, such as a text written by a model. The check looks for required and forbidden words, not for an exact sentence.

**Stub.** A stand-in for a part that the code under test calls, which returns fixed answers so the test does not need the real part.

**Driver.** A small piece of code that calls the part under test, in place of the caller that is not built yet.

Stubs and drivers together let an integration test start before every part exists. A mobile-money adapter, for example, can be tested against a stub that returns "accepted", "declined" and "timed out" before the provider's sandbox is ready. The stub is only as true as its fixed answers, so a contract test against the real sandbox must follow once it opens.

A change to a data format is tested too. A new field is safe, because old readers ignore it. A removed field or a changed type breaks them, so a schema check compares the old shape with the new one before release.

**Test plan.** A short document written before testing: what is in scope, which risks are covered and by which tests, and the exit rule that says when testing may stop.

**Test report.** A short document written after testing: which tests ran on which version, what passed and failed, and what did not run.

*Takeaway.* Test what would hurt most at the cheapest layer that can see it, check data formats against the old shape, write the plan first and report what did not run.

### 84.4 Worked example: Why a green suite hid the bug

The shop's rule is 10% off when the order has ten items or more. The code says `qty > 10`, where the rule needs `qty >= 10`. Table 84.2 lists the original tests.

**Table 84.2.** Original tests and the planted bug

| Test | Items | Price | Expected discount | Result on the bug |
| --- | --- | --- | --- | --- |
| Small order | 5 | 100 | 0 | Pass |
| Large order | 20 | 100 | 200 | Pass |
| Just over | 11 | 100 | 110 | Pass |

1. *Find the line.* The rule changes between 9 and 10 items, so the cases that matter are 9, 10 and 11.
2. *Check what the suite covers.* The tests use 5, 20 and 11. None is at 10, so none can see a wrong comparison.
3. *Add the missing test.* Ten items at 100 cost 1,000, and one tenth is 100.
4. *Get the expected value independently.* The 100 comes from reading the price list and the rule, not from calling the code. A call would return 0 on the buggy code and the test would agree with it.
5. *Run it.* The buggy code returns 0 and fails the new test. The fixed code returns 100 and passes.

Money is in minor units throughout, so every figure is a whole number.

*Steps to check why the old tests pass.*

1. Take the old test at 11 items: 11 × 100 = 1,100, and one tenth is 110.
2. Both `11 > 10` and `11 >= 10` are true, so both versions return 110.
3. At 10 items only `>=` is true, so 10 is the one count where the versions differ.

*Try it with.* Add a test at 9 items and price 100. Say the expected discount, and say whether it passes on the buggy code and on the fixed code.

### 84.5 Trade-offs in practice: Every test costs time and tells you only part

- *Many fast tests or few slow ones.* Unit tests run in milliseconds and see little. End-to-end tests see everything and take minutes. Most suites hold many of the first and a few of the second. Choose a fast unit test when a fault would show in one function; choose a slow end-to-end test only for a journey that crosses services.
- *Test everything or test by risk.* Testing everything is never finished. Testing by risk leaves the low risks untested on purpose, and the plan should say so. Test by risk when time is short; choose to test everything only for a small part where a fault costs a life or a large sum.
- *A tight tolerance or a loose one.* A tight tolerance on a load test finds small slowdowns and fails on noise. A loose one is calm and misses them.
- *Exact text or properties.* An exact-text check breaks on every harmless rewording. A property check survives rewording and can miss a subtle error.
- *Test before release or watch after it.* Tests catch the faults you thought of. Monitoring catches the rest, as in Chapter 83.

### 84.6 Common mistakes: Five ways a suite gives false comfort

- *Testing what is easy.* The tests cluster on simple cases and skip the boundary.
- *Expected values from the code.* The test repeats the bug and passes.
- *Only one layer.* Unit tests pass while two services disagree about a field.
- *A load test with no target.* Without an expected figure and a tolerance, any number looks fine.
- *A report that hides what did not run.* A gap that is not written down is not closed.

### 84.7 The lab: Catch a planted bug that the original tests miss

*Goal.* Show that the original suite passes on a planted bug, then catch the bug with a boundary test whose answer is worked out by hand. Also rank the risks and run a seeded load test and a schema check.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch84_testing_design/testing_design.py`; run it from the repository root with `python -m labs.ch84_testing_design.testing_design`. It makes no network call and prints the same output for the same seed.

*Options.* `--seed 7` and `--requests 1000` set the seed and the size of the load test (defaults 7 and 1000). `--qty 10` tries one order on the buggy and the fixed rule, and `--price 100` sets its unit price (default 100). `--users 5000` and `--rows 0` classify a test as a load, stress or volume test.

*Steps.*

1. Run the command above and read which tests fail on the buggy code and on the fixed code.
2. Run it with `--qty 10` and compare the buggy, fixed and expected values.
3. Run it with `--users 5000` and then with `--users 10 --rows 5000000`, and read the class of each.
4. Answer the exercises, then write a test plan for an earlier lab of your own.

*Results to expect (from the lab).*

```text
original suite on buggy code, failing: none
new suite on buggy code, failing: ['exactly at threshold']
new suite on fixed code, failing: none
top risk: boundary discount wrong score 16
schema v2 ok: no breaks | breaking: ['price changed type int to float']
load test p95 (ms): 202.5 expected 200.0 +/- 10.0
golden set problems: none
```

Table 84.3 runs both suites on both versions of the code.

**Table 84.3.** Test results before and after the new tests

| Suite | On the buggy code | On the fixed code |
| --- | --- | --- |
| Original, 3 tests | None fail | None fail |
| New, 5 tests | 1 fails: exactly at threshold | None fail |

The new suite adds two tests, at 10 items and at 9. Only the one at 10 fails on the bug, and it is the test the original suite lacked. The load test finds a 95th-percentile time of 202.5 ms against an expected 200 ms, inside the 10 ms tolerance. The expected figure is worked by hand: 80 + 40 × ln 20 is 199.8 ms. Adding the `colour` field passes the schema check and changing `price` from whole number to decimal fails it. The lab proves that the method catches a planted bug. It does not show that the shop has no other bug.

*When your result differs.* The load test is seeded, so the lines must match exactly. If they differ, check that you used the default `--seed 7` and `--requests 1000`; if only the p95 line differs, check the tolerance has not been changed.

*Limits of the lab.* The load test draws times from a formula, not from a real server. A real one has queues, caches and a noisy neighbour.

### 84.8 Exercises and review questions: Recall the terms, find the gap, run the lab

The answers are under Chapter 84 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. How is risk worked out, and why does it decide the order of tests?
2. Why must an expected value come from a method other than the code under test?
3. What is the difference between a stress test and a volume test?

*Apply*

4. A rule gives free delivery at 50,000 shillings or more. Which order totals would you test, and why? At which layer would you choose to test the rule, so that a fault shows cheaply?
5. A test that checks a model's answer to a question fails after a harmless rewording. What kind of check would stay steady?

*Extend the lab*

6. Run `python -m labs.ch84_testing_design.testing_design --qty 9`. What do the buggy, fixed and expected values show, and what does that say about the test at 9?
7. Run it with `--users 10 --rows 5000000`. Which class is the test?
8. Run it with `--requests 100`. Does the load test still sit inside its tolerance, and what does a smaller sample change?

*Diagnose*

9. A team writes the expected total for a discount test by running the code and pasting its output, and reports that 100% of tests pass. Find the error.

*Interview question*

10. "All your tests are green and a customer finds a bug. Where do you look first?"

*Write your own*

11. Take one rule with a number in it from your own work, such as a late fine or a bulk price. Write a test on the line and one each side of it, with answers worked by hand, then rank three risks by impact times likelihood.

### 84.9 Design record: A test plan and report for an earlier lab

May the shop release? Table 84.4 puts the test plan, written before, beside the report, written after (template in Appendix A), so the answer rests on an agreed exit rule. Here the new suite passes on the fixed build and the load test gives 202.5 ms, inside its tolerance.

**Table 84.4.** Test plan and report for the shop's discount and checkout

| Part | Entry | Check |
| --- | --- | --- |
| Scope | Discount rule and checkout of the shop lab | Named in the plan |
| Risks | The four rows of Table 84.1, worst first | Each has a test |
| Tests | Boundary at 9, 10 and 11; schema check; seeded load test; text check | Plan check in the lab |
| Exit rule | Every high-risk row has a passing test and no critical bug is open | Report agrees |
| Report | New suite fails once on the buggy build and passes on the fixed build; load test inside tolerance | Report check in the lab |
| Not run | Failure test of the payment link | Listed, not hidden |

The scores, the tolerance and the exit rule are this shop's choices. In your plan, score the risks with the people who would bear them, and fill the "Not run" row last; an empty one deserves a second look.

### 84.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* A real suite runs on every change and blocks a release when a test fails. Load tests run against a copy of production size and shape, because a small copy hides the slowdowns that matter. Tests that depend on the clock, the network or random numbers are fixed with a seed or a stand-in, or they fail by chance and are ignored. A golden set grows with each real failure and is reviewed by a person, because a property check cannot judge tone or truth. A test report names the command, the version of the code and what did not run.

*Last checked.* December 2026. This chapter names no tool version or price. The publication details of the books below were checked then.

*Review checklist.*

- Are the tests ranked by risk, with the ranking written down?
- Is there a test on each side of every boundary?
- Does each expected value come from a method other than the code under test?
- Does each risk sit at the layer that can see it?
- Does a schema change run through a compatibility check?
- Does each load test state its expected figure, tolerance and seed?
- Does the report list what did not run?

*Failure stories.* In the lab, a suite of three passing tests hides a comparison that is wrong at exactly ten items, and the fault is found only by a test on the boundary.

*Further reading.* Dennis and others on tests drawn from use-case flows and design contracts; Osmani and Djirdeh on independent expected values and golden sets; and Bellemare on schema-compatibility checks.

### 84.11 Summary: Rank the risks, test the boundary, check by hand, report the gaps

- Choose tests by risk, worst first, and say what is left untested.
- Place each test at the cheapest layer that can see the fault.
- Work out each expected value by a method other than the code.
- Give every load test a target, a tolerance and a seed, and tell stress from volume.
- Write a plan before and a report after, and list what did not run.

## Chapter 85: Reviewing a design before code exists

*Needs: Chapter 77 (an assumption is written down so it can be tested), Chapter 78 (a decision records its alternatives, and a non-goal is stated) and Chapter 84 (a plan names what was not covered). You will meet: design review, review card, walkthrough, firm decision, technical debt, debt register. Time: about 1.5 hours to read, 1 hour for the lab.*

![A designer points proudly at a large page on the wall. It shows a chain of twelve steps from a small school building to a phone, but four of the steps are torn holes. Three colleagues, two standing and one seated, look at it and smile.](../figures/illustrations/out/85.svg)

**Opening picture.** All three reviewers like the page and nobody mentions the holes. A design can have four of them and still look finished.

### 85.1 The problem: The design looks fine to everyone and still has four holes

A school asks for a service that sends fee reminders by short message service (SMS). The designer writes a one-page design: a nightly job, one SMS gateway, done. Three colleagues read it and say it looks good. Two months after launch, the bursar asks why parents who use a foreign number get nothing, why nobody planned for a gateway outage, and whether parents can reply. The design never said. How could three readers have found those gaps, and a fourth, before anyone wrote code?

### 85.2 Learning goals: Review with a card, run a walkthrough, mark decisions, track debt

By the end of this chapter you will be able to:

- review a design with a fixed card of questions, so that a gap shows as a no or an unknown;
- run a walkthrough with four named roles, so that the talk stays on the design and off its author;
- mark each decision as provisional or firm, and say what would make it firm;
- write each shortcut taken on purpose into a debt register with a cost and a trigger;
- compare a review with a list of planted gaps and score it.

### 85.3 Core ideas: Ask the same questions of every design, in a room with four roles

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

**Walkthrough.** A meeting in which the author presents a design step by step and the others look for gaps with the card. It has four roles, each held by a different person (Figure 85.1).

![Four people sit round a table with the design in the middle. Top left, the author explains the design step by step and does not defend it. Top right, the reader asks the questions on the ten-question card. Bottom left, the chair keeps the time and keeps the talk on the design. Bottom right, the scribe writes every gap down and does not fix it. An arrow leads from the scribe to the review record, which holds the gaps found, the four roles and the decisions.](../figures/part8/figure_85_1.svg)

**Figure 85.1.** Four named roles keep a review on the design and off the author. The arrow leaves from the scribe, because a gap that is not written down is soon lost. Source: section 85.3.

The author explains and does not defend. The reader works through the card and asks the questions. The scribe writes every gap down, so that nothing depends on memory. The chair keeps to the time and stops an argument that has left the design. If one person holds two roles, the review gets weaker: an author who is also the scribe records only the gaps that feel fair.

**Firm decision.** A choice the team has settled and will not reopen without a new fact. It is the other half of the provisional decision of Chapter 78. A decision stays provisional until the named fact is known, and then it becomes firm or is replaced. A review asks which decisions are still provisional and what would settle them.

**Technical debt.** A shortcut taken on purpose that makes the design cheaper today and dearer later. It is not a mistake: a mistake is unplanned, and a debt is chosen with the cost in view.

**Debt register.** A list of the shortcuts a team chose, each with its cost to repay and a trigger, the event that says it is now time to repay. Without a trigger, nothing tells anyone when to repay.

*Takeaway.* Ask every design the same questions in a room with four roles, settle provisional decisions, and keep each shortcut in a debt register with a trigger to repay it.

### 85.4 Worked example: Four gaps in the school reminder service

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
3. Read each trigger and give someone the job of watching for it.

*Cost drill.* A review also prices the design. A rural video service is quoted $40.48 a month, and every sum is right. The model is wrong: egress was priced on the 400 GB stored, not on the 3,000 GB watched, so the true bill is $248.48 (Table D.3). Ask what each cost line grows with.

*Try it with.* A third shortcut is a manual list of parents' numbers, cost 5, trigger "the list passes 200 names". Place it in the register and say which shortcut is now listed last.

### 85.5 Trade-offs in practice: A review costs time and cannot find everything

- *Early or late.* An early review of a rough design finds big gaps and misses detail. A late review of a detailed design finds detail and costs more to act on. Review early when the design is still a sketch; choose a late review once the interfaces and data are written down.
- *A fixed card or open reading.* A card finds the gaps it lists and misses the rest. An open reading finds the unexpected and misses the familiar. A good review uses the card first and then reads freely.
- *Big meeting or small.* More readers find more gaps, up to a point. As a rule of thumb, past about six the talk spreads thin and the chair loses grip. Invite more readers, up to six, when the design touches several teams; choose a small review of two or three when one team owns the whole design.
- *Pay debt now or later.* Repaying at once costs time now. Waiting costs more if the trigger is missed. The trigger exists so that the choice is made on purpose.
- *Firm early or provisional long.* A firm decision lets others build. A provisional one keeps options open and leaves others unsure what to rely on.

### 85.6 Common mistakes: Five ways a review gives false comfort

- *Reviewing the person.* Comments on the author, not the design, end the honesty of the next review.
- *No card.* Readers see only what is on the page and never what is missing.
- *One person, two roles.* The author who also takes notes records only the kind comments.
- *Debt with no trigger.* The register becomes a list of things nobody will ever do.
- *A review with no record.* A gap that is spoken and not written is forgotten by Monday.

### 85.7 The lab: Find the gaps planted in a design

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

Table 85.3 compares the sample reader's card with the planted gaps.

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

### 85.8 Exercises and review questions: Recall the terms, find the gap, run the lab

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

### 85.9 Design record: A completed review card and walkthrough record

Two months later, when the bursar asks what was checked, Table 85.4 has the answer. It is the completed review record (template in Appendix A) for the reminder service, and it lists all four gaps the lab's card finds, not only the two the sample reader saw.

**Table 85.4.** Review record for the school reminder service

| Part | Entry | Check |
| --- | --- | --- |
| Design reviewed | SMS fee reminders, one page | Named in the record |
| Roles | Author Asha, reader Brian, scribe Cathy, chair Dan | Four different people |
| Gaps found | No alternative, undeclared assumption, no non-goal, no failure plan | Each closed or owned |
| Decisions | Nightly job provisional until the first month of reports | Each marked |
| Debt | Table 85.2 rows | Each has a cost and trigger |
| Not covered | Security view and ten-minute read | Listed, not hidden |

The names and costs belong to this example. In yours, give each gap an owner and a date, and write what the review left out while everyone is still in the room.

### 85.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Real reviews are short and regular. Many teams review a design in writing first and meet only for the gaps that need talk. A card grows with each real failure: when a gap slips past, a row is added so that it is asked next time. Debt registers are read at planning meetings, and the trigger is checked then. A review record is kept with the design, so that a later reader sees what was asked and what was left open.

*Review checklist.*

- Is the design reviewed by someone other than the author, before code?
- Is the card the same for every design?
- Are the four roles held by four different people?
- Is every decision marked provisional or firm?
- Does every debt row have a cost and a trigger?
- Does the record list what the review did not cover?

*Failure stories.* In the lab, a one-page design that three readers call fine hides four gaps, and the sample reader's card finds only two of them.

*Further reading.* Petre and van der Hoek on how expert designers weigh alternatives and hold decisions open; the essays collected by Monson-Haefel for practitioners' views on design judgement; and Dennis and others on structured walkthroughs.

### 85.11 Summary: Use the card, split the roles, mark decisions, price the debt

- Review every design with the same card, before code exists.
- Give the four walkthrough roles to four people, and write every gap down.
- Mark each decision provisional or firm, and say what would settle it.
- Put each shortcut in a debt register with a cost and a trigger.
- Record what the review did not cover.

## Chapter 86: Interfaces people can use

*Needs: Chapter F3 (text is bytes under an encoding), Chapter 28 (a client asks and a server answers) and Chapter 77 (a requirement names the real constraints of the user). You will meet: Unstructured Supplementary Service Data (USSD), short message service (SMS), navigation map, input validation, error message, low literacy, step count, quick usability test. Time: about 1.5 hours to read, 1 hour for the lab.*

![At dusk a tired woman sits on the bench of a bus shelter with a bag beside her and frowns at an orange keypad phone in her hand. Across the road a man waits under a street lamp and a minibus passes.](../figures/illustrations/out/86.svg)

**Opening picture.** The day was long, the light is going and the phone has refused without saying why. The screen has to work for her.

### 86.1 The problem: Eleven key presses to send money, and a dead end

A mobile-money menu takes eleven steps to send a payment, each a key press or a typed entry. At the amount screen, a user who types 50 sees the word Error and nothing else. There is no key to go back and no hint that the lowest amount is 500. The user dials again, and many do not. What would a menu look like that a tired stranger on a basic phone can finish, and how would its owner show that it really helped?

### 86.2 Learning goals: Fit the screen, map the paths, write the message, measure the change

By the end of this chapter you will be able to:

- fit a USSD or SMS screen inside its character limit and count the steps to a goal;
- draw a navigation map and find the dead ends in it;
- write validation rules and error messages that tell the user what to do next;
- design for low literacy, low-end phones and more than one language;
- measure steps and errors for the same scripted users before and after a redesign.

### 86.3 Core ideas: A road sign for a tired stranger

Think of a road sign. It is read at speed by someone who is tired and does not know the road. It has a few words, a clear next move and no way to mislead. A phone screen in the field is read the same way, on a small display, in the sun, often in a second or third language.

**USSD.** Unstructured Supplementary Service Data: a short text menu that a phone opens over the mobile network by dialling a code such as `*165#`. It needs no app and no data plan, and it works on the cheapest handset. The session is short, and each screen has a small character budget.

**SMS.** Short Message Service: a text message sent over the mobile network. One message part holds a fixed number of characters, and a longer text is cut into several parts, each billed and delivered on its own. Unlike USSD, an SMS has no session: the user reads it later.

The limits in Table 86.1, which the lab uses, differ by alphabet, because a letter outside the basic Global System for Mobile Communications (GSM) set forces a wider encoding (Chapter F3).

**Table 86.1.** Screen text limits for USSD and SMS, with source and as-of date

| Channel | Limit | Why it matters | Source and as-of date |
| --- | --- | --- | --- |
| USSD screen | About 182 characters | A longer screen is cut or refused | 3GPP TS 23.038, 22 Dec 2026 |
| SMS part, basic GSM letters | 160 characters | Plain text fits one part | 3GPP TS 23.038, 22 Dec 2026 |
| SMS part, wider alphabet | 70 characters | One Ethiopic or Arabic letter makes the whole message use it | 3GPP TS 23.038, 22 Dec 2026 |

The first two figures come from packing 7-bit letters: 160 bytes hold 182 of them and 140 bytes hold 160. The third is the same 140 bytes at two bytes a letter. An operator may set a lower limit, so check yours before you rely on one. The lab counts parts in a simplified way and ignores the extra header that real long messages carry.

**Navigation map.** A drawing of every screen of a menu and every move between screens. It shows how many steps a goal takes and where a user can get stuck. Figure 86.1 draws the original and the redesigned menu side by side.

![Two maps side by side, each read from the top. The original menu has 13 screens and needs 11 steps to send money: start, type, network, phone, confirm_phone, amount, confirm_amount, pin, fee, reason, receipt, sent. From amount, a bad amount leads to bad_amount, a dead end with no way forward or back. A wrong entry at phone or pin shows the same screen again. The redesigned menu has 6 screens and needs 5 steps: start, phone, amount, confirm, pin, sent. A wrong entry at phone, amount or pin shows the same screen again with a message, and answering no at confirm goes back to start. A tick marks the last screen of each map, sent.](../figures/part8/figure_86_1.svg)

**Figure 86.1.** A map shows dead ends and long paths at a glance. The old menu has a screen with no way out, and the new one has none. Source: section 86.3.

A dead end is a screen that is not final and offers no way forward or back. The map makes it visible at once, and a script can find it.

**Input validation.** A check that what the user typed is acceptable, made before the system acts on it. Validation protects the system, and a good one also helps the user, by naming what is wrong.

**Error message.** The text shown when validation fails. A good one says what happened and what to do next. "Invalid" says only that something is wrong. "Enter digits only, for example 5000." says what to do.

**Low literacy.** A reading ability that makes long words, long sentences and unfamiliar terms hard. It is common, it is not a measure of intelligence, and it shapes the design: short words, an example in every prompt, numbers instead of typed words, and the user's own language where the system can offer it.

**Step count.** The number of key presses or entries a user makes to reach a goal. Fewer steps mean fewer chances to slip and fewer people who give up. A step the system could answer for itself is a cost with no benefit.

**Quick usability test.** A short test in which a few real users try to finish a task on a paper sketch or a clickable prototype while you watch and note where they stop or err. Test with about five users from each user group, fix what they trip on, then test again. A model by Nielsen and Landauer (1993) found that a handful of users uncovers most of the common problems in a design. Rarer problems need more users, so treat five as a start. Keep the wording and the keys the same across USSD, SMS and the app, so that a user who learns one channel is not lost in another. Example: five market vendors dial a paper copy of the USSD menu and try to send money.

Low-end phones add a last limit. They have small screens, no touch and no app store. A design for them uses plain text, short screens and keys the phone really has.

*Takeaway.* Validate input and name what is wrong, write errors that say what to do, use short words and few steps, and design for the cheapest phone your users carry.

### 86.4 Worked example: Sending money in five steps

The original menu asks several questions before the user reaches the money: the kind of transfer, the network, a confirmation of the number and more. The lab replays one clean session on it: eleven steps. Walk through the redesign.

1. *Cut menu depth.* The start screen lists seven services. The redesign lists three and a More key, so the choice is small.
2. *Remove questions the system can answer.* The original asks whether the receiver is on the same network. The redesign takes the number and works that out itself. It also drops the reason for the payment.
3. *Show an example in every prompt.* "Phone number" becomes "Receiver's phone, 10 digits, for example 0771234567".
4. *Make each error say what to do.* The original answered every failure with Invalid, bad or Error. Table 86.2 sets the messages side by side.
5. *Leave no dead end.* An error returns the user to the same prompt to try again.

**Table 86.2.** Error messages before and after the redesign

| Where | Before | After |
| --- | --- | --- |
| Phone number | Invalid | Enter 10 digits, for example 0771234567. |
| Amount typed as 50 | Error (a dead end) | Amount must be 500 to 500000 shillings. Enter it again. |
| Amount with a letter | Error (a dead end) | Enter digits only, for example 5000. |
| PIN | Invalid | Enter your 4 digit PIN. |

The minimum and maximum amount here, 500 and 500000 shillings, are values for this example, not the rules of any real operator.

*Steps to check the gain.*

1. Read the steps for one clean session: 11 before.
2. Read the totals for six users: 59 steps before, 32 after.
3. Divide: 32 / 59 is about 54%, under the 65% the lab's test asks for.

*Try it with.* A message reads "Amount error". Rewrite it for an amount typed as 100 so that it names the next action, using the limits in Table 86.2.

### 86.5 Trade-offs in practice: Short screens cost clarity, and clever ones cost trust

- *Few steps or confirmation.* A confirm screen costs one step and prevents a wrong payment. The redesign keeps one, and drops the ones that confirm what the user has just typed. Ask for confirmation when a mistake moves money and cannot be undone; drop a confirm screen that only repeats what the user typed a moment ago.
- *Short or complete.* A screen near the limit says everything and is hard to read. A shorter one needs a second screen. Choose by the user's task.
- *One language or several.* One language is cheaper to build and test. Several widen the reach and multiply every screen, and a wider alphabet may cut the SMS limit from 160 to 70.
- *Free text or choices.* Numbered choices are hard to mistype. Free text, such as an amount, is needed sometimes and needs the strongest validation.
- *Strict or forgiving.* Strict validation protects the system. Forgiving validation accepts 5,000 as 5000 and spares the user. Decide on purpose which each field is. Validate strictly when a wrong value is costly, such as a phone number; choose forgiving for formatting that cannot change the meaning.

### 86.6 Common mistakes: Five ways a menu loses its users

- *A dead end.* An error screen with no way out sends the user back to the start.
- *A message that does not say what to do.* "Invalid" leaves the user guessing.
- *A question the system could answer.* Each one is a step that can go wrong.
- *No example.* A prompt without an example is read differently by every user.
- *Counting only the happy path.* A menu that takes five steps when nothing goes wrong and fifteen after one typing slip is not a five-step menu.

### 86.7 The lab: Measure the redesign on the same users

*Goal.* Check the screens of both menus, find the dead ends, replay scripted sessions and compare steps, errors and completions for the same six users before and after.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch86_interfaces/interfaces.py`; run it from the repository root with `python -m labs.ch86_interfaces.interfaces`. It makes no network call and prints the same output on every run.

*Options.* `--screen "text"` checks a screen against the USSD limit. `--sms "text"` counts SMS parts. `--amount 100` validates an amount and prints the message. `--message "Invalid"` checks that an error message names the next action. With no option the lab prints the full comparison.

*Steps.*

1. Run the command above and read the dead ends, the two single sessions and the totals for six users.
2. Run it with `--amount 100` and read the message.
3. Run it with `--message "Invalid"` and read the check.
4. Answer the exercises, then draw the navigation map of a menu you use.

*Results to expect (from the lab).*

```text
dead ends before: ['bad_amount'] | after: none
one clean session before: {'reached': 'sent', 'steps': 11, 'errors': 0}
bad amount before: {'reached': None, 'steps': 6, 'errors': 1}
six users before: {'steps': 59, 'errors': 5, 'completed': 4}
six users after:  {'steps': 32, 'errors': 2, 'completed': 6}
screens over the limit: none
SMS parts for a 161 character message: 2
message for '' -> Enter the amount in shillings, for example 5000.
message for '12a' -> Enter digits only, for example 5000.
message for '100' -> Amount must be 500 to 500000 shillings. Enter it again.
```

Table 86.3 adds up the six users.

**Table 86.3.** Steps, errors and completions for six users before and after

| Menu | Steps | Errors | Completed |
| --- | --- | --- | --- |
| Original | 59 | 5 | 4 of 6 |
| Redesigned | 32 | 2 | 6 of 6 |

The redesign cuts steps to about 54% of the original and errors from 5 to 2. The lab's test asks for at most 65% of the steps and at most half the errors, and both hold. Part of the gain comes from a modelling choice: the six users make fewer mistakes on the new menu because its prompts show an example and its messages say what to do. That is a claim about this design, and a lab cannot prove it for real people. A real test uses real users.

*When your result differs.* The lab has no random part, so the output must match exactly. If it differs, check that you ran it from the repository root with no option; if only a single-session line differs, check the `--amount` or `--message` you passed.

### 86.8 Exercises and review questions: Recall the terms, fit the screen, run the lab

The answers are under Chapter 86 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Say what USSD and SMS are, and one way they differ.
2. What is a dead end in a menu, and how would a navigation map show one?
3. Why must an error message name the next action?

*Apply*

4. A USSD screen is 183 characters long. Does it pass?
5. A plain message is 161 characters long. How many SMS parts does it need?
6. Rewrite the message "Invalid" for a phone-number field so that it says what to do. Then say what changes for a user with low literacy who reads another language.

*Extend the lab*

7. Run `python -m labs.ch86_interfaces.interfaces --amount 100`. What does it print?
8. Run it with `--message "Invalid"`. What does the check report?
9. Run it with `--sms "hello"`. How many parts?

*Diagnose*

10. A reminder of 150 plain English letters fits one SMS part. The team sends the same text in Amharic and plans for one part per message. Find the error.

*Interview question*

11. "Users drop out of our mobile menu at the third screen. How do you find out why and fix it?"

*Plan a test*

12. Plan a quick usability test of the send-money menu: say who the five users are, what task each gets and what you will write down.

*Write your own*

13. Draw the navigation map of a form, a phone menu or a counter queue that people near you struggle with. Count the steps to the goal, redraw it with fewer, and rewrite two of its messages so that each says what to do next.

### 86.9 Design record: A screen specification with its measured change

The operator must decide whether to replace a menu that people already know. Table 86.4 gives the case in one screen specification (template in Appendix A): six screens, five steps, no dead end, and 59 steps cut to 32 for the same six users.

**Table 86.4.** Screen specification for the redesigned send-money menu

| Part | Entry | Check |
| --- | --- | --- |
| Screens | Six: start, phone, amount, confirm, PIN and sent | Each under 182 characters |
| Steps to goal | Five | Counted by the lab |
| Errors | Each names the next action | Message check passes |
| Dead ends | None | Dead-end check passes |
| Measured change | 59 to 32 steps, 5 to 2 errors for six users | Same users on both menus |
| Not covered | Real users, other languages, a low-vision test | Listed, not hidden |

Those six users are scripted. For your own menu keep the rows, but take the last measured change from real people, and check the 182 characters with your operator.

### 86.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Real menus are tested with real users on real handsets, because a lab script cannot find the screen that confuses people. Operators limit session time, and a session that times out loses the user's progress, so a long task is split. Languages multiply screens, and each needs its own length check. Teams track the share of users who finish each screen, because a drop at one screen points at the fault. Messages that carry money or a personal identification number (PIN) need care, since an SMS can be read by anyone who holds the phone.

*Review checklist.*

- Is every screen inside its character limit, in every language offered?
- Is there a navigation map, and does it show no dead end?
- Does every error message say what to do next?
- Does every prompt show an example?
- Were steps and errors measured on the same users before and after a change?
- Does the record list what was not tested?

*Failure stories.* In the lab, the original menu strands a user who types an amount of 50 at a dead end, and four of six scripted users finish it, against all six on the redesign.

*Further reading.* Dennis and others on interface design, navigation, validation and messages in systems analysis and design. Jakob Nielsen and Thomas K. Landauer, "A mathematical model of the finding of usability problems", Proceedings of INTERCHI '93, ACM, 1993, pages 206 to 213.

### 86.11 Summary: Fit the screen, map the paths, say what to do next, measure

- Keep each screen inside its limit, and count characters in every language.
- Draw a navigation map and remove every dead end.
- Write each error message to say what to do next, with an example.
- Count steps and errors on the same users before and after a change.
- Record what was not tested.

## Chapter 87: Understanding and changing an existing system

*Needs: Chapter 44 (an outbox saves a row and its message in one transaction), Chapter 78 (a diagram answers one question) and Chapter 84 (a test needs an expected value that does not come from the code). You will meet: legacy system, coupling map, hidden dependency, characterisation test, staged migration, strangler approach, change data capture, parallel run. Time: about 2 hours to read, 1 hour for the lab.*

![In a school office two people are about to lift a table that carries a computer. One sits on a wooden box and points at an orange cable tied to the table leg. Three cables with blank tags run to sockets; the orange one runs through a doorway to the bursar in the next room.](../figures/illustrations/out/87.svg)

**Opening picture.** Three cables were on the list. The fourth, which nobody wrote down, runs to the bursar next door, like the fees report.

### 87.1 The problem: Nobody knows who reads the results table

A school runs marks entry, report cards and transcripts on one shared table of results. Its owner wants to move that table to a new store. The documents say that one program writes to it and two read it. A week before the move, someone finds that the fees report reads it too, to hold back pupils who failed, and nobody wrote that down. The move would have broken the fees report on the first day. How do you change a system you did not build, without breaking what you cannot see?

### 87.2 Learning goals: Map it, pin it, move it in steps, get the data out

By the end of this chapter you will be able to:

- draw a coupling map from what the code does, not from what the documents say;
- record the current behaviour as a set of checks before you change anything;
- plan a move in stages, each small enough to test and to undo;
- choose a way to get data out of an old system: polling, change capture or an outbox;
- choose between a parallel run, a big bang, a phased move and a pilot.

### 87.3 Core ideas: Pin the old behaviour, then move one piece

Think of moving the pipes in an old house. You do not know where every pipe runs, and the plan on file is out of date. You trace the real pipes, photograph what works now, and move one run at a time, checking the taps after each.

**Legacy system.** A system that is in use and that matters, but that its current team did not build and does not fully understand. It is called legacy because of what the team knows about it, not because of its age. It earns money or serves pupils today, so it cannot simply be stopped.

**Coupling map.** A drawing of which programs read and write which shared data, built from what the code does, because the documents say only what was meant. Figure 87.1 draws the school's map.

![Data flows left to right. On the left marks_entry writes the results table. Arrows run from results to three programs on the right: report_cards and transcripts, whose reads are in the documents, and fees_report, whose read is drawn as a thick dashed orange line because the documents do not mention it. The fees table, below results, is also read by fees_report, and that read is documented.](../figures/part8/figure_87_1.svg)

**Figure 87.1.** Shared data is the strongest coupling and the hardest to see. The dashed orange line is the read that no document mentions, so a change to the results table would break it without warning. Source: section 87.3.

**Hidden dependency.** A read or write that the code makes and the documents do not mention. In the lab it is the fees report reading `results`. A hidden dependency is found by comparing what the documents declare with what the code touches, and the lab does exactly that.

**Characterisation test.** A check that records what a system does now, right or wrong, so that you can see when a change alters it. You do not decide what is correct. You write down today's answers, from the data and by hand, and keep them as the standard. A characterisation test is the safety net for a change you do not fully understand.

**Staged migration.** A move made in small steps, each of which leaves the system working and can be undone. First an interface goes in front of the data. Then each program is moved onto the interface, one at a time. Last the data is moved behind it. At every stage the characterisation tests must pass.

There are three ways to get data out of an old system, and Table 87.1 gives the weakness of each.

**Table 87.1.** Ways to get data out of a legacy system

| Method | How it works | Strength | Weakness |
| --- | --- | --- | --- |
| Polling | Ask the table now and then for the latest rows | Simple, and needs no change to the old system | Misses the earlier of two changes to a row between polls |
| Change data capture | Read the database's own log of changes | Sees every change, in order | Needs access to the log and a reader to run |
| Outbox | The old program writes the row and an event in one transaction (Chapter 44) | Never loses an event | Needs a change to the old program, and consumers must ignore repeats |

**Change data capture.** Reading the log in which a database records each change, so that every change is seen, including each of two changes made to the same row between polls. It needs no change to the old programs, but it does need access to the log.

**Parallel run.** Running the old and new systems together on the same input and comparing their answers, before anyone relies on the new one. It is the safest way to move and the costliest, and it is possible only when both can run at once.

**Strangler approach.** A staged migration in which a thin layer in front of the old system sends each piece of work to the old or the new code. Pieces move to the new code one at a time, and the old code shrinks until nothing is sent to it and it is switched off. The name comes from a vine that grows around a tree. In the school's case, one results interface routes reads of the old table or the new store, and the fees report moves last.

*Takeaway.* Map the system from what the code does, record today's answers before you change anything, move in stages that can be undone, and choose the way to get data out by what you can change.

### 87.4 Worked example: Move the results table in three stages

The school has four programs: marks entry, report cards, transcripts and the fees report. Walk through the move.

1. *Build the coupling map from the code.* `results` is written by marks entry and read by report cards, transcripts and the fees report. The documents list only the first two readers. The difference is the hidden dependency. Table 87.2 records it.
2. *Record the behaviour.* Before any change, work out by hand five answers from the six rows of data: three report-card averages (70, 45 and 90), one transcript for pupil s2, and the list of pupils cleared by the fees report (s1 and s3). These five checks are the characterisation.
3. *Stage 0, the starting point.* Three programs read the table directly. All five checks pass.
4. *Stage 1, an interface.* Put a results interface in front of the table. Move report cards and transcripts onto it. The fees report still reads the table, so one direct reader remains. All five checks pass.
5. *Stage 2, the new store.* Move the fees report onto the interface too, because the map showed it must be moved. Replace the table with a new store behind the interface. No program reads the table. All five checks pass.

Had the map missed the fees report, stage 2 would have broken it, and the fees check would have failed at once, which is why the checks come first.

*Steps to check stage 1.*

1. Start with three direct readers of the table: report cards, transcripts and the fees report.
2. Move report cards and transcripts onto the interface: 3 − 2 = 1 direct reader remains.
3. Run the five checks; all pass, so stage 1 is safe.

*Try it with.* A fifth program, the library report, also reads `results` but is missing from the documents. Say what Table 87.2 would show for it, and how many direct readers stage 0 would then have.

**Table 87.2.** Declared and actual reads of the results table

| Program | Documents say it reads | Code shows it reads | Gap |
| --- | --- | --- | --- |
| Report cards | results | results | none |
| Transcripts | results | results | none |
| Fees report | fees | fees and results | hidden read of results |

Table 87.3 adds the way back from each stage.

**Table 87.3.** The three stages: current picture, target picture and the checks at each step

| Stage | Who reads the table directly | Recorded behaviours kept | Undo by |
| --- | --- | --- | --- |
| 0, current | Report cards, transcripts, fees report | 5 of 5 | Nothing to undo |
| 1, interface | Fees report | 5 of 5 | Point the two programs back at the table |
| 2, target | Nobody | 5 of 5 | Keep the table until the new store has run for a period, then retire it |

### 87.5 Trade-offs in practice: Safe moves cost time, fast ones cost nerve

- *Parallel run or big bang.* A parallel run catches differences before users do and costs two systems at once. A big bang is cheap and puts every user at risk at once. Choose a parallel run when a wrong answer would reach users or money; choose a big bang only for a change you can reverse in minutes.
- *Poll or capture.* Polling is simple and is enough when a late or merged view does not matter. Capture is exact and needs the log.
- *Change the old program or leave it alone.* An outbox needs a change to code you do not trust. Capture reads from outside.
- *Few big stages or many small ones.* Small stages are easier to test and undo and take longer. Choose small stages when the data is shared by many programs; choose one stage only for a table with a single reader.
- *Record behaviour first or fix first.* A bug you find while recording is tempting to fix at once. Record it, and fix it as a separate change, so that a failing check always means that something moved.

### 87.6 Common mistakes: Five ways to break what you could not see

- *Trusting the documents.* They say what was meant. The code says what happens.
- *Changing before recording.* Without a recorded behaviour, nobody can say what the change altered.
- *Moving everything at once.* A failure then has no obvious cause and no way back.
- *Recording the answers from the new code.* The expected values must come from the old data and by hand, or the test proves nothing (Chapter 84).
- *Forgetting the quiet readers.* A monthly job that reads the table is found only by reading the code, or on the day it fails. A partner who queries the tables directly is another; give them an API instead (Chapter 6).

### 87.7 The lab: Map, record, move, and send events safely

*Goal.* Build the coupling map, find the hidden dependency, check the five recorded behaviours at each of three stages, deliver events through an outbox despite failures, and compare polling with change capture.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch87_legacy_change/legacy_change.py`; run it from the repository root with `python -m labs.ch87_legacy_change.legacy_change`. It makes no network call and prints the same output on every run.

*Options.* `--stage 1` checks the five behaviours at one stage (0, 1 or 2). `--events 3 --fail 2` sends three events through the outbox with the first send of event 2 failing, and `--no-duplicates` stops the network repeating deliveries. `--changes 3` makes one row change three times and compares polling with capture. `--both no --risk low --users 20` asks for a move strategy. With no option the lab prints the full comparison.

*Steps.*

1. Run the command above and read the coupling map, the hidden dependency and the three stages.
2. Run it with `--stage 1` and read which program still reads the table directly.
3. Run it with `--changes 3` and compare what polling and capture see.
4. Run it with `--both no --risk low --users 20` and read the strategy.
5. Answer the exercises, then draw the coupling map of a system you know.

*Results to expect (from the lab).*

```text
results: read by fees_report, report_cards, transcripts; written by marks_entry
fees: read by fees_report; written by no program here
hidden dependencies: [('fees_report', 'results')]
stage | passed | direct readers of the table
0 | 5/5 | 3
1 | 5/5 | 1
2 | 5/5 | 0
outbox with two failed sends and duplicate deliveries: {'delivered': [1, 2, 3, 4, 5], 'pending': 0}
polling sees: [('a', 2)] | change capture sees: [('a', 1), ('a', 2)]
strategy for a school of 30 users, high risk, cannot run both: pilot
```

Every stage keeps all five recorded behaviours, as Table 87.4 shows.

**Table 87.4.** Test results at each stage of the migration

| Stage | Behaviours kept | Direct readers of the table |
| --- | --- | --- |
| 0 | 5 of 5 | 3 |
| 1 | 5 of 5 | 1 |
| 2 | 5 of 5 | 0 |

The outbox delivers each of five events once, although two sends fail and the network repeats deliveries, because a failed event stays pending and the consumer ignores a repeat. A row and its event are saved together or not at all. The lab's data is six rows and four programs, so it shows the method and does not show how long a real move takes.

*When your result differs.* The lab has no random part, so the output must match exactly. If it differs, check that you ran it from the repository root; if only the outbox line differs, check that `--events`, `--fail` and `--no-duplicates` are as in the example.

*Limits of the lab.* The system is six rows and four programs held in memory. A real legacy system has years of data, programs nobody remembers and no recorded behaviour.

### 87.8 Exercises and review questions: Recall the terms, map the reads, run the lab

The answers are under Chapter 87 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is a hidden dependency, and how is one found?
2. What is a characterisation test, and why are its expected values worked out by hand?
3. Name the three ways to get data out of an old system.

*Apply*

4. A job reads a table that the documents do not list it as reading. What do you do before moving the table, and what is the first of the stages, small enough to test and to undo?
5. A row changes twice between two polls. What does polling see, and what does change capture see?
6. A school of 20 users, low risk, cannot run both systems. Which strategy, and why not a parallel run?

*Extend the lab*

7. Run `python -m labs.ch87_legacy_change.legacy_change --stage 1`. What does it print?
8. Run it with `--events 3 --fail 2 --no-duplicates`. What is delivered?
9. Run it with `--changes 3`. What does polling see?

*Diagnose*

10. A team puts an interface in front of the table, moves the data behind it, then moves the readers one at a time, and runs the characterisation tests once at the end. Find the error.

*Interview question*

11. "We must move our old database behind a new service, and nobody knows what reads it. Where do you start?"

*Write your own*

12. Pick a register, price list or spreadsheet that several people around you depend on. Watch who really reads it and compare that with who is meant to. Plan its replacement in three stages, with three recorded answers to check at each stage.

### 87.9 Design record: A migration plan with its recorded behaviour

The school's owner has to agree to the move, and will ask what happens if it fails. The migration plan in Table 87.5 (template in Appendix A) answers with three stages, a way back from each, and five recorded answers that the lab finds unchanged at every stage.

**Table 87.5.** Migration plan for the results table

| Part | Entry | Check |
| --- | --- | --- |
| Coupling map | One writer, three readers | Built from the code, not the documents |
| Hidden dependency | Fees report reads results | Planted gap, found by comparison |
| Recorded behaviour | Five answers worked out by hand | Pass at every stage |
| Stages | Three, each with a way back | Table 87.3 |
| Data out | Outbox for programs you can change, change capture for the rest | Table 87.1 |
| Strategy | Pilot (30 users, high risk, cannot run both) | Lab's strategy function |
| Not known | Monthly and yearly jobs, real data volume | Listed, not hidden |

The pilot is chosen because this school has 30 users, a high risk and no way to run both systems. Your own facts may point to another strategy. Fill the "Not known" row first: it tells you what to look for before stage 1.

### 87.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Real systems have jobs that run monthly or yearly, reports that someone reads once a term, and programs that nobody remembers. Teams find them by logging every access to the old table for a full business cycle before the move. Change capture needs a database that exposes its log and permission to read it. A migration usually keeps the old store read-only and in place for a period, so there is a way back. Data volume changes the plan: a copy that takes minutes in a test can take days in production.

*Review checklist.*

- Was the coupling map built from the code, and compared with the documents?
- Are the recorded behaviours worked out from the old data, not from the new code?
- Does each stage leave the system working, with a way back?
- Is the way to get data out chosen on purpose, with its weakness named?
- Is there a period for which the old store is kept?
- Does the plan list what was not known?

*Failure stories.* In the lab, the fees report reads the results table without the documents saying so, and a move that followed the documents would have broken it.

*Further reading.* Carter on staged migration and source of record. Bellemare on outbox, change capture and duplicate handling in event-driven systems.

### 87.11 Summary: Map from the code, pin the behaviour, move in stages

- Build the coupling map from what the code does and compare it with the documents.
- Record today's behaviour as checks before you change anything.
- Move in stages that can each be tested and undone.
- Pick polling, capture or an outbox for the data, and name the weakness of the choice.
- Record what was not known.

#### Part 8 closer: Looking back

This part showed that method is what lets someone else trust your design.

*Mixed exercise.* A clinic owner says, "The booking system must be fast." Rewrite this as a requirement that can be tested, and name one other group who should be asked.

*Answer.* For example: "At least 95% of booking requests return within 2 seconds, with 200 receptionists using the system at once on the clinic's usual connection." It names a measure, a limit, a share, a load and a condition (Chapter 77). Ask also the nurses or patients who use it, and whoever pays and runs it.

*Next.* Part 9 applies these habits to three kinds of system that builders are now asked for.
