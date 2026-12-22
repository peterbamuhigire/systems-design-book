---
title: "How systems get built"
description: "A client who says make it nice cannot say when the work is done. Turn wishes into tests and record the choices, then test it in a lab you run yourself."
chapter: F2
part: 0
needs: [F1]
read_minutes: 90
lab_minutes: 45
updated: 2026-12-23
---

*Needs: [Chapter F1](ch:F1) (a system has parts, a boundary and failures). You will meet: lifecycle, stakeholder, requirement, testable requirement, quality attribute, target, decision record, essential complexity, accidental complexity. Time: about 1.5 hours to read, 45 minutes for the lab.*

![Inside a school office a bursar sits at her desk and looks at a screen that has stopped halfway, with an hourglass on it. Through the wide window behind the desk a line of parents waits outside, each holding up a phone.](../images/chf02-opening.svg)

**Opening picture.** Hundreds of parents try to pay in the same hour, and the page is slow. Nobody ever agreed how fast "quick" had to be.

## F2.1 The problem: A client who says "make it nice" cannot say when the work is done

A school asks a small team to build a way for parents to pay fees by phone. The bursar writes five wishes on a sheet. Payment should be quick. It must not lose anybody's money. Parents should get proof. It should work on the last day of term. The school should see an up-to-date list.

The team builds for six weeks. On the last day of term, 600 parents try to pay in one hour. The page is slow, a few payments are missing from the list and the bursar says it is not what she asked for. The team says it is quick. She says it is not. Nobody can settle the argument, because "quick" never had a number.

How do you turn a wish like "quick" into a sentence that a test can pass or fail? This chapter does it for all five.

## F2.2 Learning goals: Turn wishes into tests and record the choices

By the end of this chapter you will be able to:

- Describe the stages of the lifecycle and the gates between them.
- Name the stakeholders of a system and say what each needs.
- Rewrite a vague wish as a requirement that a test can pass or fail.
- State a quality as a number with a target and a way to measure it.
- Write a decision record with options, a choice and a reason.
- Judge code from a tool by the checks you run before you trust it, and say how a designer reads this book.

## F2.3 Core ideas: Stages, people, tests and recorded choices

**Lifecycle.** The series of stages that a piece of software passes through from idea to retirement. Figure F2.1 draws a simple one: understand the need, specify it, design, build, test, release, operate. In words: seven stages run from top to bottom, and beside each one stands the deliverable that the stage must produce. Each stage before the last ends at a gate. The gate asks whether the deliverable is good enough, and it either accepts the work or sends it back. A requirements list is the deliverable of the second stage. A tested build is the deliverable of the fifth.

![Seven stages run down the left: understand, specify, design, build, test, release and operate. An arrow leads from each to the deliverable it must produce: the need, a requirements list, a design, code, a tested build, a release and a running service. After each of the first six deliverables a diamond marks a gate. A gate that accepts the work opens the next stage; a gate that refuses it sends the work back to the same stage.](../images/chf02-figure-2-1.svg)

**Figure F2.1.** The lifecycle and its gates. A gate either opens the next stage or sends the work back to the stage it came from. Source: section F2.3.

**Stakeholder.** Anybody who is affected by the system or who can affect it. The user is one stakeholder. There are others, and Table F2.1 lists the five you will meet most often.

**Table F2.1.** Stakeholders and what each needs

| Stakeholder | Who they are in the school-fees system | What they need |
| --- | --- | --- |
| Payer | The parent who pays | A fast payment and a receipt |
| User | The bursar who reads the list | A list that is right and recent |
| Operator | The person who keeps it running | Clear alarms and a way to restart |
| Maintainer | The developer who changes it later | Code and records they can read |
| Regulator | The body that sets rules for money and data | Records that show who paid, and when |

**Requirement.** What the system must do or be, written as a testable sentence.

**Testable requirement.** A requirement that a test can pass or fail. It needs two things: a verb that says what happens, and a number that says how much, how fast or how many. "Payment should be quick" has neither. "A parent completes a fee payment in under 30 seconds at the 95th percentile" has both. The word percentile is explained under Target, below.

**Quality attribute.** A property of the system as a whole, such as speed, safety, availability or ease of change. To make a quality testable, give it a target and a measure.

**Target.** A number that says how good is good enough, plus a measure that says how you will check it. Speed becomes "95 parents in 100 finish in under 30 seconds". The measure is the 95th percentile of the time from tap to confirmation, and the target is 30 seconds. A percentile is the value that a stated share of the readings do not exceed; [Chapter F10](ch:F10) explains it fully.

**Decision record.** A short note that says what you chose, what else you considered and why. It lists at least two real options and one more: do nothing. It names what would make you change your mind. A year later, when someone asks why the system takes mobile money and not cards, the record answers in one minute.

Designers also separate two kinds of difficulty.

**Essential complexity.** Difficulty that belongs to the problem itself: parents pay different amounts at different times, and the rules cannot be made simpler.

**Accidental complexity.** Difficulty that comes from the way we chose to build: a tool that needs ten steps where two would do.

Remove accidental complexity. Respect the essential kind.

Read code before you trust it. Run it, change one number and check that the output changes in the way you predicted. This rule applies to code that you write, code in this book and code produced by a tool that writes code for you. Make it run, make it right, then make it fast, and check each step.

*Takeaway.* Turn each wish into a test with a number, record each choice with its reason, and run the code before you trust it.

## F2.4 Worked example: Five wishes become five requirements and one decision

The five wishes become five requirements. Table F2.2 gives each one a verb, a number, a measure and a target.

**Table F2.2.** Five wishes and their testable requirements

| Wish | Requirement | Measure | Target |
| --- | --- | --- | --- |
| Payment should be quick | R1: A parent completes a fee payment in under 30 seconds at the 95th percentile | 95th percentile of time from tap to confirmation | 30 seconds |
| Must not lose money | R2: The ledger records every confirmed payment: 0 payments lost in 10,000 test payments | Confirmed payments minus recorded payments | 0 lost in 10,000 test payments |
| Parents get proof | R3: A parent receives an SMS receipt within 60 seconds of 99 of every 100 payments | Share of receipts sent within 60 seconds | 99 in 100 |
| Works on the last day | R4: The system survives 500 payments in one minute on the last day of term | Payments per minute with no errors | 500 |
| Always up to date | R5: The school sees each new payment in its list within 5 minutes | Delay from payment to list | 5 minutes |

Check the first row. The wish "Payment should be quick" has no number, and no verb that says what the system does. The check reports `no number` and `no verb`. R1 has "completes" as its verb and "30 seconds" as its number, so it passes.

Now the decision: which payment channels to accept. The options are mobile money only, mobile money and cards, and do nothing. Mobile money is cheap and most parents have a phone. Cards reach more parents but add fees and security work. Doing nothing leaves the cash queues and the lost receipts. The team chooses mobile money only, because it meets R1 to R5 at the lowest cost. It will revisit the choice after one term, if more than 10 parents in 100 cannot pay. These numbers are assumptions for the example.

To check a wish yourself, follow these steps.

1. Read the wish and underline the thing it is about.
2. Ask which verb says what the system does for that thing. If there is none, the check reports `no verb`.
3. Ask which number says how much, how fast or how many. If there is none, the check reports `no number`.
4. Write the measure and the target in the same row, as in Table F2.2.

*Try it with.* Take the wish "Reports should load fast". Write a requirement with a verb, a number, a measure and a target, then change the number from 3 seconds to 10 seconds and say who would notice.

## F2.5 Trade-offs: Precise requirements cost effort and save arguments

- *Write testable requirements first.* You gain: An end to arguments about "done". You pay: Hours of talking with the client. Choose this when the case is: any work that someone will pay for.
- *Start building and clarify later.* You gain: Early progress you can show. You pay: Rework when the client sees it. Choose this when the case is: a small experiment you will throw away.
- *Strict gates at each stage.* You gain: Faults found early, when they are cheap to fix. You pay: Slower stages. Choose this when the case is: money, health or safety systems.
- *Light gates.* You gain: Fast delivery. You pay: Faults found late. Choose this when the case is: prototypes and internal tools.

## F2.6 Common mistakes: Five ways a brief goes wrong

- *Writing a quality with no number.* The symptom is a team and a client who each think they are right. The fix is to give every quality a measure and a target.
- *Asking only the user.* The symptom is a system that the operator cannot keep running. The fix is to list all five stakeholders in Table F2.1 and ask each one.
- *Skipping the decision record.* The symptom is a new developer who undoes a choice without knowing why it was made. The fix is to write four lines: the options, the choice, the reason and the revisit rule.
- *Listing only the options you like.* The symptom is a record that shows one real option. The fix is to include "do nothing" every time.
- *Trusting code because it runs.* The symptom is a payment function that works when nothing goes wrong and loses money on a timeout. The fix is to read it and test the failure cases first.

## F2.7 The lab: Turn five wishes into five tests and one record

*Goal.* Run a checker that rejects a vague wish and accepts a testable requirement, then read a decision record that the checker also checks.

*Setup.* Python 3.11 or later, no extra packages. The code is `labs/f02_lifecycle/requirements.py`.

*Steps.*

1. Run `python -m labs.f02_lifecycle.requirements`.
2. For each of the five wishes, read the requirement it became and its measure and target.
3. Find the line that says a vague wish is rejected. Read the two problems it reports.
4. Read the decision record: its options, its choice, its reason and its revisit rule.
5. Write your own sixth requirement about a school-fees quality that is not on the list, with a verb and a number. Write it for one of the stakeholders in Table F2.1, say what that stakeholder needs from it, and compare it with the checker's rule.

*Results to expect.* All five requirements print `ok`. The vague wish "Make it nice" is rejected with two problems, `no number` and `no verb`. The decision record lists three options (mobile money only, mobile money and cards, do nothing), names mobile money only as the choice and reports no problems.

*When your result differs.* The five requirements and the rejected wish print the same every time, because the checker has no randomness. If "Make it nice" passes, you probably edited the rule; restore the file. If your own sixth requirement is rejected, read the two problems it reports and add the missing verb or number.

*Limits of the lab.* The checker only tests the shape of a requirement, a verb and a number. It cannot tell whether the number is the right one for the school, which only talking to parents and testing can show.

*Check your work.* You have finished the lab when you can answer yes to each:

- [ ] Each requirement I wrote has a verb and a number.
- [ ] I can say why "Make it nice" was rejected.
- [ ] I can point to "do nothing" in the decision record that I read.

## F2.8 Exercises: Recall the words, test a wish, record a choice

*Recall*

1. What two things make a requirement testable?
2. Name the five stakeholders in Table F2.1.
3. What does a gate do?

*Apply*

4. Rewrite "The app should load fast" as a testable requirement with a measure and a target. Use any numbers you can defend and mark each as an assumption.

*Extend*

5. Write a decision record for "Should the school add card payments next term?" with three options and a revisit rule.
6. A tool that writes code gives you a payment function. List three things you check before you trust it.

*Write your own*

7. Ask someone at your school, shop or clinic for one thing that they wish worked better. Turn the wish into a requirement with a verb, a number, a measure and a target. Then describe a test that it could fail.

The answers are under Chapter F2 in the free answers book, *Systems Design by Doing: Answers to the Questions*. Each states the answer, then the common wrong answer and why it is wrong.

## F2.9 Design record: A requirements table and a decision record

The school keeps two records (templates in Appendix A). Its **requirements table** is Table F2.2, which says when the work is done. Its **decision record** is Table F2.3, which says why the team left cards out. The figure that can reopen the choice is in the last row: more than 10 parents in 100 who cannot pay.

**Table F2.3.** Decision record for the school-fees payment channels

| Item | Entry |
| --- | --- |
| Decision | Which payment channels to accept |
| Context | Parents use mobile money, cards and cash at the bursar's office |
| Options | Mobile money only; mobile money and cards; do nothing |
| Chosen | Mobile money only |
| Why | It meets R1 to R5 at the lowest cost; cards wait until a term of data exists |
| Revisit | After one term, if more than 10 parents in 100 cannot pay |

For your own system, write the last row first. Choose a number that you can count without extra work, as the bursar can count the parents who still come to the office with cash.

## F2.10 Notes for practitioners: Requirements, gates and decisions in production

Skippable on a first reading.

*Production realities.* Requirements change. Keep them in a list with an identifier for each, so that a change is a visible edit and not a quiet one. A requirement that nobody can test usually hides a disagreement. Find the disagreement and settle it.

*Review checklist.*

- Does every requirement have a verb, a number, a measure and a target?
- Is each number marked as measured or as an assumption?
- Does the list cover all five stakeholders?
- Does each stage end in a deliverable that someone checks?
- Does each important decision have a record with a "do nothing" option?
- Does each record say what would reverse it?

*Failure stories.* The school-fees case is a teaching example. Its failure is six weeks of work with no agreed number for "quick". The lab's checker would have refused that wish on the first day.

*Further reading.* [Chapter 77](ch:77) on writing requirements and [Chapter 78](ch:78) on decision records. Appendix A holds the templates used in this chapter.

## F2.11 Summary: Give every wish a number and every choice a record

- A lifecycle is a series of stages, and each stage before the last ends in a gate.
- Name the stakeholders: the payer, the user, the operator, the maintainer and the regulator.
- A testable requirement has a verb and a number.
- A quality is a number with a target and a way to measure it.
- Write down what you chose, what else you considered and what would change your mind.
