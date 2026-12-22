---
title: "Long-running workflows and sagas"
description: "The loan is paid out and the customer is told it failed. Name the steps, keep the status true, undo by reversal, set the limits, then test it in a lab."
chapter: 88
part: 9
needs: [6, 11, 27]
read_minutes: 120
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 6](ch:6) (an idempotency key makes a retry safe), [Chapter 11](ch:11) (a retry needs a limit) and [Chapter 27](ch:27) (a saga is a business action in local steps with an undo for each). You will meet: long-running workflow, visible status, step key, unknown outcome, attempt limit, reversing entry. Time: about 2 hours to read, 1 hour for the lab.*

![Outside her house a woman holds one bundle of banknotes while a messenger in a helmet hands her an identical second bundle, picked out in orange. The messenger who brought the first bundle rides away on a motorcycle. On a small table a phone shows a cross.](../images/ch88-opening.svg)

**Opening picture.** The first loan had arrived, but her phone said it had failed, so she asked again. The messengers stand for the two payments.

## 88.1 The problem: The loan is paid out and the customer is told it failed

A lender pays out small loans by phone. One request checks the customer, reserves money in the pool, sends the money, records the loan and sends a notice. The sending step times out. The program cannot tell whether the money went. It shows "Failed", and the customer applies again. The money had gone, so the customer now holds two loans and the lender has paid twice. How can a flow of many steps, over seconds or days, end every failure in a state someone can explain?

## 88.2 Learning goals: Name the steps, keep the status true, undo by reversal, set the limits

By the end of this chapter you will be able to:

- split a business flow into steps, each with a key, an effect and an undo;
- show the user a status that is true at every moment, including "pending";
- undo a step by adding a reversing entry and never by deleting the old one;
- set an attempt limit and decide what happens when it runs out;
- choose between a conductor (orchestration) and events only (choreography).

## 88.3 Core ideas: Every step can be done again, and every step can be undone

Think of a courier delivering a parcel through three depots. At each depot the parcel is scanned. If a depot loses it, the earlier scans stay, because they are true, and a new scan records that the parcel went back. Nothing is rubbed out, and anyone can ask where the parcel is.

**Long-running workflow.** A business flow made of several steps that takes longer than one request, so that it can be stopped half way by a failure, a restart or a wait. It cannot be one database transaction, because a transaction cannot span a bank, a provider and a phone. [Chapter 27](ch:27) called the pattern a saga. This chapter adds what the user sees, what a retry may do and when to stop.

**Step key.** A value that names one effect of one flow, such as `L1:send` for the send step of loan L1. The step checks the key before it acts, so doing the step twice changes nothing. It is an idempotency key ([Chapter 6](ch:6)) kept for each step, not for each request, because a retry may come from the program as well as from the client.

**Unknown outcome.** What a caller knows after a timeout: the work may have been done, may not, or may be half done. The step cannot be treated as failed or as done. The safe response is to ask again with the same step key, which reports the result without repeating the effect, and to undo only if the answer is a refusal.

**Attempt limit.** The number of tries a step gets before the flow gives up and undoes what it did. Without a limit a failing step retries for ever and holds the customer's money. The limit is a choice of cost: a higher one absorbs more short faults and holds money longer. If every try at a payment timed out, a real flow must not cancel yet: it shows "pending" and asks the provider until it knows. The lab cancels at once because its undo always works.

**Reversing entry.** A new record that cancels an earlier one, such as a posting of equal size in the opposite direction. The old record stays, because it is true history, and the pair shows both what happened and what was undone ([Chapter 81](ch:81)). This is how a step is compensated.

**Visible status.** A line the user can read at any moment that says what is happening and is true. It must include the awkward states, such as "pending" and "cancelled, money returned". A status that says "Failed" while the money is on its way is worse than none.

Either one conductor runs the flow, or the services pass it along by events. Table 88.1 compares the two.

**Table 88.1.** Orchestration and choreography compared

| Point | Orchestration | Choreography |
| --- | --- | --- |
| Who knows the whole flow | One conductor | Nobody; each service knows its trigger and its output |
| Reading the flow | One place | Follow events across services |
| Adding a step | Change the conductor | Add a service and change the one before it |
| Failure handling | The conductor calls each undo in reverse order | Each service must listen for a failure event |
| Fits | Four steps or more, or one team | Three steps or fewer, across three teams or more |

Figure 88.1 sets three things side by side for each step of the loan: what the customer reads, what the program does and what would undo it.

![Top row: five phone screens with the status the customer reads at each step: Checking eligibility; Reserving funds; Sending money; Recording the loan; Sending your notice. Middle row: the five steps, joined by arrows from left to right: check eligibility, reserve 500,000, send the money, record the loan, send one notice. Bottom row: under steps 2, 3 and 4 is an undo each: move it back, reversing entry, mark it void. Steps 1 and 5 have none. An orange arrow leads down from each of steps 2, 3 and 4, when it fails for good, to its own undo. The undos run from right to left and end at a phone that reads Loan cancelled, money returned, where a failed step 1 also leads. After step 5 a phone reads Loan paid out. If only the notice fails, it reads Loan paid out, notice will follow.](../images/ch88-figure-88-1.svg)

**Figure 88.1.** Each step that moves money or changes the loan book has an undo, and the undos run in reverse order. Step 1 has nothing to undo, and step 5 is a notice that can be sent later. Source: section 88.4.

An undo must be safe to run when the effect never happened and safe to run twice, because the program often cannot tell which case it is in.

*Two-phase commit and the saga.* One way to keep several systems in step is two-phase commit: a coordinator asks every party to prepare, and only when all say yes does it tell them all to commit. It gives the same all-or-nothing result as one transaction, but each party holds its locks from the prepare to the final word. If the coordinator fails in between, the parties are blocked, unable to commit or to roll back, until it returns. That is tolerable inside one database and wrong across a bank, a provider and a phone, which may be slow or offline for hours. A saga takes the other trade. Each step commits at once, so nothing blocks, and a failure is answered with an undo. The price is isolation, not durability: while the flow runs, other readers can see the half-done state, such as money reserved but not yet sent. Every committed step is still permanent, which is why the undo must be a new reversing entry. Take a savings-group payout split across two mobile-money providers. If the second send fails, the first send stays in the record, and a reversing entry returns the money.

A flow that takes longer than a request starts with `202 Accepted`, a flow id and a status link, so the customer can leave and come back. A mobile-money callback can arrive after the customer has given up. Look the flow up by its id, apply the callback once through the step's key, and show the true status. A callback for a flow already cancelled and reversed is recorded, and the money is returned ([Chapter 9](ch:9)).

*Takeaway.* Give each step a key and an undo that is safe to repeat, treat a timeout as unknown and ask again, cap the attempts, and show a status that is true.

## 88.4 Worked example: Five steps, one timeout and a true status

The lender's flow has five steps and the pool holds 1,000,000, with all money in whole minor units. A loan is 500,000.

1. *Check eligibility.* No money moves, so there is no undo.
2. *Reserve funds.* Move 500,000 from the pool to a reserved account, under the key `L1:reserve`. The undo moves it back.
3. *Send the money.* Move it from reserved to outbound and ask the provider to send it, under the key `L1:send`. The undo adds a reversing entry.
4. *Record the loan.* Mark loan L1 active. The undo marks it void.
5. *Send the notice.* One notice, under the key `L1:notice`. There is no undo, because the money is out. If it fails, the status is "Loan paid out, notice will follow".

Now the send step times out once. The flow cannot tell whether the money went, so it tries again with the same key. The key shows the effect was done, so nothing is repeated, and the flow goes on. Suppose instead that the send step fails on every try. After the attempt limit the flow undoes the failed send and then the reserve, in reverse order, and the user sees "Loan cancelled, money returned". Table 88.2 lists what the user sees at each point.

**Table 88.2.** Status shown to the user at each step

| Point in the flow | Status text |
| --- | --- |
| Checking the customer | Checking eligibility |
| Money set aside | Reserving funds |
| Money going out | Sending money |
| Loan entered in the book | Recording the loan |
| Notice going out | Sending your notice |
| All steps done | Loan paid out |
| A step failed for good and was undone | Loan cancelled, money returned |
| Only the notice failed | Loan paid out, notice will follow |

The lab shows the same line when step 1 fails, although no money has moved by then. A finished product would say "Loan refused, no money moved", so that the status stays true.

The undo runs for the step that failed as well as for the steps before it. A timeout or a failure after the effect may have done the work, and an undo that has nothing to undo is harmless.

*Steps to follow one send.*

1. Reserve 500,000: the pool holds 1,000,000 - 500,000 = 500,000.
2. The send times out; retry under the same key `L1:send`. The key shows the effect is done, so the money moves once.
3. Record the loan and send the notice. The status reads "Loan paid out".

*Try it with.* The send fails on every try. Say which steps are undone, in what order, and what the pool holds at the end.

## 88.5 Trade-offs in practice: More retries absorb faults and hold money longer

- *Attempt limit.* A high limit absorbs short faults and holds the customer's money and the pool's reserve for longer. A low limit cancels sooner and cancels loans that would have worked.
- *Undo or forward repair.* Undoing is simple to reason about. Pushing on with a repair is better when the step before cannot be undone, such as a message already sent.
- *Orchestration or choreography.* One conductor is easy to read and is one more thing to run and to keep up. Events only has no centre and no single picture of the flow. Choose orchestration when the flow has many steps and one team; choose events only for a few steps owned by several teams.
- *Status detail.* A detailed status helps the customer and the support desk and commits you to keeping it true.
- *Step keys kept for how long.* A key that is kept for a short time lets a late retry repeat the effect. A key kept for ever fills storage. Keep it longer than the longest retry. Choose a long key life when a retry can arrive hours late; choose a short life only when every retry is over within minutes.

## 88.6 Common mistakes: Five ways a flow ends in a state nobody can explain

- *Treating a timeout as a failure.* The work may have been done. Ask again with the same key.
- *Undoing by deleting.* A deleted entry leaves no history, and a second undo may delete something it should not.
- *No undo for the failing step.* The step that timed out may have done its work, so it needs an undo too.
- *A status that lies.* "Failed" for a loan that is on its way brings a second application.
- *Retrying without a limit.* The flow holds money for ever and hides the fault.

## 88.7 The lab: Inject a failure at every step and check the end state

*Goal.* Run the five-step flow with a failure injected at every step, in three ways and for two lengths of time, and prove that every run ends consistent.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch88_sagas/sagas.py`; run it from the repository root with `python -m labs.ch88_sagas.sagas`. It makes no network call and prints the same output on every run.

*Options.* `--step send --mode timeout --permanent` injects a failure at one step. The modes are `before`, `after` and `timeout`, and `--permanent` makes the failure repeat on every attempt. `--retries 0` removes retries. `--steps 3 --teams 5` asks which style fits. With no option the lab prints all 30 cases.

*Steps.*

1. Run the command above and read the 30 cases and the line that counts inconsistent end states.
2. Run it with `--step send --mode timeout --permanent` and read the status, the undo order and the accounts.
3. Run it with `--step notify --mode after --permanent` and read why the money stays out.
4. Run it with `--step reserve --retries 0` and count the attempts.
5. Run it with `--steps 3 --teams 5` and then with `--steps 5 --teams 1`.
6. On paper, write the reversing entry that the undo of the send step adds to the outbound account, and check that no earlier entry is ever deleted.

*Results to expect (from the lab).* These lines are picked out of a longer output. The first four come from step 1 and the last two from step 2.

```text
30 injected failures, 0 inconsistent end states
choreography: {'pool': 500000, 'reserved': 0, 'outbound': 500000}
places that know the flow: 5 | orchestration: 1
style for 5 steps, 1 team: orchestration | for 3 steps, 5 teams: choreography
status: cancelled | attempts at send: 3 | compensated: send,reserve
accounts: {'pool': 1000000, 'reserved': 0, 'outbound': 0} | problems: none
```

Table 88.3 groups the 30 cases by the step that failed.

**Table 88.3.** Injected failures and final states

| Step | Failure once | Failure on every attempt | Undo order | Money |
| --- | --- | --- | --- | --- |
| Eligibility | Done after 2 attempts | Cancelled | None | Pool back to 1,000,000 |
| Reserve | Done after 2 attempts | Cancelled | reserve | Pool back to 1,000,000 |
| Send | Done after 2 attempts | Cancelled | send, reserve | Pool back to 1,000,000 |
| Record | Done after 2 attempts | Cancelled | record, send, reserve | Pool back to 1,000,000 |
| Notify | Done after 2 attempts | Paid out, notice pending | None | 500,000 stays out |

A failure once is absorbed by one retry and sends the money once, because every effect carries a key. A permanent failure before the notice cancels the loan and returns the money. A permanent failure at the notice leaves the money out, which is right, because the loan is paid. The lab's flow has five steps and no real network, so it shows the method and does not show real timing or a real provider's behaviour.

*When your result differs.* The lab is deterministic, so the output must match exactly. If it differs, check that you ran it from the repository root; if only one case differs, check `--step`, `--mode`, `--permanent` and `--retries`.

*Limits of the lab.* The flow has five steps held in memory, and its undo of a sent payment always works. A provider may refuse to take a payment back. A real flow has a network, a provider with its own rules and failures that arrive in any order.

## 88.8 Exercises and review questions: Recall the terms, trace the flow, run the lab

The answers are under Chapter 88 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is an unknown outcome, and why is it not a failure?
2. Why does an undo add a new entry and not delete an old one?
3. What does a step key protect against?

*Apply*

4. The record step fails for good. Which undos run, and in which order?
5. The notice step fails for good. Why is the loan not cancelled?
6. A flow has three steps across five teams. Choose between a conductor (orchestration) and events only (choreography), and say what would change at six steps and one team.

*Extend the lab*

7. Run `python -m labs.ch88_sagas.sagas --step send --mode timeout --permanent`. What status does the user see last, and is it true at that moment?
8. Run it with `--step reserve --retries 0`. How many attempts are made?
9. Run it with `--steps 5 --teams 1`. Which style is chosen?

*Diagnose*

10. A team retries a timed-out payment step with a fresh step key each time, to be safe. Find the error.

11. A team says its saga is as safe as a database transaction because every step is stored. Find the error.

*Interview question*

12. "A payment step timed out and we do not know if it went. What do you do next?"

*Write your own*

13. Choose a paid job with four or five steps, such as having school uniforms made. In a table, give each step a key, an effect and an undo. Step three gets no answer, then is refused: write the undo order, the final money and the status the customer reads.

## 88.9 Design record: A workflow record for a flow you design

A support clerk with a worried customer on the line needs to know where a loan can stop and what the customer was told. The workflow record in Table 88.4 (template in Appendix A) fixes both. Its undo rule rests on the lab's count: 30 injected failures and no inconsistent end state.

**Table 88.4.** Workflow record for the loan flow

| Part | Entry | Check |
| --- | --- | --- |
| Steps | Eligibility, reserve, send, record, notify | Each has a key, an effect and an undo or a stated reason for none |
| Attempt limit | 3 attempts per step (the lab's default) | Lab: attempts equal retries plus 1 |
| Undo rule | Reversing entries in reverse order, including the failing step | Lab: 0 inconsistent end states in 30 cases |
| Status | Eight texts, including cancelled and notice pending | Table 88.2 |
| Style | Orchestration (five steps, one team) | Lab's style function |
| Not known | Real provider timing, daily retry volume | Listed, not hidden |

Three attempts is the lab's default, not a recommendation. Set your own limit from how long a customer can wait with the money held, and ask your provider first whether a sent payment can be taken back at all.

## 88.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* A real flow runs for minutes or days, so its state lives in a store, and a restart must pick it up where it stopped. A provider may answer late or twice, and may offer a way to ask whether a payment went. Retries need delays that grow and a spread of timing ([Chapter 11](ch:11)). Money flows need a ledger that stays balanced ([Chapter 81](ch:81)). Some steps cannot be undone, such as a message sent, and for those the design uses a forward repair and an honest status. Support staff need a screen that shows each flow and its state.

*Review checklist.*

- Does every step have a key, and is it checked before the effect?
- Is every undo safe to run twice and safe when nothing happened?
- Does the flow treat a timeout as an unknown outcome?
- Is there an attempt limit, and what happens when it runs out?
- Is every status text true, including pending and cancelled?
- Can support see where each flow stands?

*Failure stories.* In the lab, a timeout at the send step is the case that would pay twice without a step key, and the lab's keys make the retry safe.

*Further reading.* Bellemare on sagas, orchestration and choreography, and on duplicate handling in event-driven systems.

## 88.11 Summary: Key every step, undo by reversal, show the truth, stop retrying

- Split the flow into steps and give each a key, an effect and an undo.
- Treat a timeout as an unknown outcome and ask again with the same key.
- Undo by adding reversing entries, in reverse order, including the failing step.
- Set an attempt limit and say what happens when it runs out.
- Keep the status true at every moment and record what was not known.
