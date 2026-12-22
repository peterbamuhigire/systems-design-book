---
title: "What a system is"
description: "A payment that leaves the sender's phone can still fail somewhere she cannot see. Name the parts of a system and predict what a failure looks like."
chapter: F1
part: 0
needs: []
read_minutes: 60
lab_minutes: 30
updated: 2026-12-23
---

*Needs: nothing. You will meet: system, boundary, component, input, output, flow, interface, feedback loop, failure. Time: about 1 hour to read, 30 minutes for the lab.*

![In a small Ugandan shop a woman and an older shopkeeper stand on either side of the counter. Each frowns at a phone: hers a smartphone, his a keypad phone. A bag of sugar and a loaf of bread wait on the counter between them.](../images/chf01-opening.svg)

**Opening picture.** One sale, two phones. Neither the customer nor the shopkeeper can tell whether the money has moved, so the sugar and bread wait.

## F1.1 The problem: A payment that leaves the sender's phone can still fail somewhere she cannot see

Amina sends 5,000 shillings from her phone to a shop till. She taps "Send" and waits. Nothing happens for ten seconds. Then she sees an error. Did the money leave her account? She does not know. The shop owner does not know either. Both of them phone the support desk.

Behind that one tap sit several parts that pass the request along: the app, the network, the mobile-money service, the ledger that keeps the balances, and the service that sends the receipt. If any one of them stops, Amina sees something different. Four of those five failures leave her money safe. The fifth takes her money and hides the proof.

This chapter names those parts, follows the payment through them and then breaks each one in turn. What does Amina see each time, and has her money moved?

## F1.2 Learning goals: Name the parts of a system and predict what a failure looks like

By the end of this chapter you will be able to:

- Name the parts, the boundary, the inputs, the outputs and the flows of a system described in a story.
- Trace one mobile-money transfer from the sender's phone to the ledger and list every hand-off.
- Explain a feedback loop and give one example that steadies a system and one that runs away.
- Predict what happens to the money and to the person who sent it when one part fails.

## F1.3 Core ideas: A system is parts, a boundary and the flows between them

**System.** A set of parts that work together to do something that no part does alone. A market stall chain is a system. A grower picks tomatoes, a carrier brings them to town, a stall holder sells them and a buyer takes them home. Remove the carrier and the buyer gets no tomatoes, though every other part is fine.

**Component.** One part of a system that you can name and point at. In the stall chain the carrier is a component. In Amina's payment the ledger is a component.

**Boundary.** The line that separates the system from everything else. Inside the line are the parts you design and are answerable for. Outside the line is the environment: the people, the other systems and the weather you do not control. You draw the boundary yourself, and you can draw it in more than one place. Draw it around the mobile-money company and Amina's phone is outside. Draw it around the whole payment and her phone is inside. Decide where it goes before you start, because everything outside the line is something you must expect and cannot command.

**Input and output.** An input is something that crosses the boundary into the system. An output is something that crosses it going out. For the mobile-money service, an input is "send 5,000 shillings from this phone to that till". An output is "payment done" or "payment refused". Figure F1.2 draws one system with its boundary, its inputs and its outputs. In words: the components stand inside a dashed line, which is the boundary. An arrow that crosses the line on its way in is an input, and an arrow that crosses it on its way out is an output.

**Flow.** The movement of something between two components: a message, a sum of money or a file. Every arrow in a diagram of a system is a flow. Each arrow also needs a name for what it carries and a direction. Figure F1.1 draws the five flows of Amina's payment.

![Four parts stand in a row: Amina's phone app, the mobile network, the mobile-money service and the ledger. Numbered arrows 1 to 3 join them. Arrow 4 leads from the ledger down to the fifth part, the notification, and arrow 5 carries its SMS to both phones. A request lost at arrow 1, 2 or 3 has moved no money. A failure at arrow 4 or 5 comes after the money has moved, and only the proof is lost.](../images/chf01-figure-1-1.svg)

**Figure F1.1.** Mobile-money transfer from phone to ledger. A failure at arrows 1 to 3 moves no money; a failure at arrows 4 and 5 loses only the proof. Figure G.1 explains the shapes and arrows. Source: section F1.4.

**Interface.** The agreed way for one component to ask another for something. The ledger's interface might say: "give me two account numbers and an amount in whole shillings, and I will tell you whether the money moved". A component that follows its interface can be replaced by another one that follows the same interface, and the parts around it do not notice.

![A dashed boundary holds three components: the app, the payment service and the ledger, joined by arrows. An arrow labelled input, send 5,000, enters from a customer on the left. An arrow labelled output, done or refused, goes back to the customer. The mobile network, the bank and the power supply stand outside the boundary: they are the environment.](../images/chf01-figure-1-2.svg)

**Figure F1.2.** A system, its boundary, inputs and outputs. Everything inside the dashed line is ours to change; everything outside it can fail without asking us. Source: section F1.3.

**Feedback loop.** A chain in which the output of a system comes back to change its input. There are two kinds, and the difference matters. A loop that shrinks a gap steadies the system. A loop that widens a gap makes it run away. Figure F1.3 shows both with the same shape of drawing. In words:

- A room thermostat steadies. The room gets too hot, the thermostat switches the heater off, the room cools and the thermostat switches it on again. The gap between the room and the target stays small.
- A queue at a payment service can run away. The service slows down, so users press "Send" again, so the service gets more requests, so it slows down further. Each turn of the loop makes the next one worse.

![Two rings of four boxes, each read clockwise. Left, a thermostat: the room is too hot, the heater goes off, the room cools, the heater comes on, and back to the start; the gap to the target stays small. Right, a payment service: the service slows, users press Send again, more requests arrive, the queue grows, and the service slows further; each turn is worse.](../images/chf01-figure-1-3.svg)

**Figure F1.3.** A feedback loop that steadies and one that runs away. Follow each ring round once: on the left the gap closes, and on the right each turn makes the next one worse. Source: section F1.3.

**Failure.** The moment a component stops doing what its interface promises. A failure is not the same as a mistake: a disk that wears out and a network cable that someone cuts are failures that nobody made on purpose. Designers expect failures. The skill is to know in advance what each failure looks like from the outside.

*Takeaway.* Draw the boundary first, name every flow with what it carries, and expect each part to fail in a way you can describe from outside.

## F1.4 Worked example: Five parts, five arrows and what each failure hides

Amina's 5,000-shilling transfer runs through five parts in a fixed order. Figure F1.1 draws the chain: app, network, mobile-money service, ledger, notification. Follow the numbers 1 to 5. Each arrow is a hand-off from one part to the next.

An arrow is not one step. It hides a short chain of steps: connect, send, wait and confirm. Each of those four can fail on its own. Table F1.1 lists what each arrow hides.

**Table F1.1.** What each arrow in the transfer hides

| Arrow | What it stands for | What can go wrong |
| --- | --- | --- |
| App to network | The phone opens a connection and sends the request | No signal; the phone sends nothing |
| Network to service | The request travels to the provider | The request is lost or arrives too late |
| Service to ledger | The service asks the ledger to move 5,000 | The service cannot reach the ledger |
| Ledger to notification | The ledger tells the receipt service that money moved | The receipt is never sent |
| Notification to phones | An SMS goes to both phones | The SMS is delayed or lost |

Now break one part at a time. We switch off the app, then the network, then the service, then the ledger, then the notification service, and ask what Amina sees each time.

1. *App off.* The app will not open. Nothing was sent. No money moved.
2. *Network off.* The request times out, which means that the app waits for a set time and gives up. Nothing reached the provider. No money moved.
3. *Service off.* The provider answers "service unavailable". No money moved.
4. *Ledger off.* The service has checked the personal identification number (PIN) and the limit but cannot move the money. The payment is refused. No money moved.
5. *Notification off.* The ledger moved 5,000 shillings. The receipt never arrived. Amina sees "paid, but no receipt".

The result to remember is the last line. A failure before the ledger moves nothing. A failure after the ledger moves the money and hides the proof. This is why a designer makes the receipt a separate step that can be tried again, and why Amina should check her balance before she sends the money a second time.

*Try it with.* Change the amount to 50,000 shillings and add a sixth part, a fraud check, between the service and the ledger. Switch it off. What does Amina see, and did money move? (Answer: the payment is held, no money moved, because the check sits before the ledger.)

## F1.5 Trade-offs: Where you draw the boundary decides what you can promise

Drawing the boundary tightly gives you less to design and more to depend on. Drawing it widely gives you more control and more to build.

- *Tight boundary (the service only).* You gain: A small system you can test fully. You pay: You rely on phones and networks you do not run. Choose this when the case is: a team that owns one service.
- *Wide boundary (phone to ledger).* You gain: One owner for the whole experience. You pay: More parts, more failures, more people. Choose this when the case is: a product team that is answerable for the customer.
- *One large component.* You gain: Few hand-offs, few arrows to fail. You pay: One failure takes everything down. Choose this when the case is: a first version of a small system.
- *Many small components.* You gain: Each can fail and be fixed alone. You pay: Every arrow is a new place to fail. Choose this when the case is: a system that must keep running while parts change.

## F1.6 Common mistakes: Four ways to misread a system

- *Drawing boxes and no arrows.* The symptom is a diagram that lists parts but cannot tell you what happens when one stops. The fix is to draw every flow and name what it carries.
- *Forgetting the environment.* The symptom is a design that works on a test network and fails in a village with weak signal. The fix is to list every input that crosses the boundary and ask who controls it.
- *Treating an arrow as instant and safe.* The symptom is code that never handles a timeout. The fix is to list connect, send, wait and confirm for each arrow, as in Table F1.1.
- *Counting a repeat as new.* The symptom is a second payment after the first one succeeded, because the sender saw an error. The fix is to design for a failure after the ledger, so that the sender can learn the true state.

## F1.7 The lab: Trace a transfer and switch off one part

*Goal.* Run a toy transfer, then switch off each part in turn and read what Amina sees.

*Setup.* Python 3.11 or later, no extra packages. If you have never opened a terminal or installed Python, work through [Chapter F6](ch:F6) first. The code is `labs/f01_system/transfer.py`. Money is a whole number of minor units (the smallest whole pieces of a currency), so 5,000 shillings is the whole number 5000.

*Steps.*

1. Open a terminal in the folder that holds the repository.
2. Run `python -m labs.f01_system.transfer`.
3. Read the first trace. Every part says `ok` and the ledger changes by 5000.
4. Read the five traces that follow. In each, one part says `FAILED` and the later parts do not run.
5. For each failed part, write down what Amina sees and whether money moved. Check your answers against the output below.
6. Run the command a second time. The output is the same, because the lab has no randomness.

*Results to expect.* With every part working, the outcome is `ok` and the ledger change is 5000. The other five traces each end in an outcome line. Side by side, the five outcomes are:

```text
app                    app_will_not_open                 ledger change 0
network                request_timed_out                 ledger change 0
mobile_money_service   service_unavailable               ledger change 0
ledger                 payment_refused_no_money_moved    ledger change 0
notification           paid_but_no_receipt               ledger change 5000
```

*When your result differs.* The five outcomes should match exactly, because the lab has no randomness and no clock. If one differs, you most likely edited the file or run an older copy of the repository. Run `git status` to see which files changed, and restore the file (Chapter F6 explains Git). A Python older than 3.11 can also fail to start.

*Limits of the lab.* It is a toy chain in one process, so it cannot show a real delay or two parts that disagree. Its network also fails only on the way in. On a real network the reply can be the part that is lost, and then the sender sees the same timeout although the money has moved.

*Check your work.* You have finished the lab when you can answer yes to each:

- [ ] I can name the five parts in order without looking.
- [ ] I can say which single failure moves money and why the sender cannot tell.
- [ ] I got the same output on my second run.

## F1.8 Exercises: Recall the terms, trace a system, change the design

*Recall*

1. In one line each, define boundary, input and flow.
2. Name the five parts of the transfer in order.
3. Is a cut network cable a failure or a mistake? Explain in one sentence.

*Apply*

4. A school bus system has a driver, a bus, a route and parents who wait at stops. Draw it as parts and flows. Mark the boundary at the school gate and name two inputs and two outputs.

*Extend*

5. Add a sixth part, a fraud check, between the mobile-money service and the ledger. What does the sender see if the fraud check fails? Does money move?
6. Give one feedback loop in a payment system that steadies and one that runs away. Say which input changes in each.

*Write your own*

7. Choose a service that people near you depend on, such as a water point, a canteen or a bus stage. Draw its boundary and name five parts. Switch off each part in turn and fill in a table like Table F1.2, with one row for each part.

The answers are under Chapter F1 in the free answers book, *Systems Design by Doing: Answers to the Questions*. Each states the answer, then the common wrong answer and why it is wrong.

## F1.9 Design record: A failure-mode table for the transfer

A **failure-mode table** (template in Appendix A) decides which failures need work of their own. Table F1.2 takes one row from each outcome that the lab printed. The last row settles the decision. It is the only one with a ledger change of 5000, so the receipt gets a retry and a place in the history, while the other four need only a clear answer.

**Table F1.2.** Failure-mode table for the five-part transfer

| Part | What the sender sees | Money moved? | What the design must do |
| --- | --- | --- | --- |
| App | App will not open | No | Nothing; the sender tries again later |
| Network | Request timed out | No | Tell the sender to check the balance first |
| Mobile-money service | Service unavailable | No | Show a clear message and retry later |
| Ledger | Payment refused | No | Refuse cleanly; keep no half-finished record |
| Notification | Paid, no receipt | Yes | Retry the receipt; show the transfer in history |

For your own system, put your parts in the first column and rename the third. A clinic would ask "Medicine given?" and a bus company "Seat taken?". Start with the rows where the answer is yes.

## F1.10 Notes for practitioners: Hand-offs, timeouts and receipts in production

Skippable on a first reading.

*Production realities.* Real payment chains have more than five parts, and several of them belong to other companies. A hand-off across a company boundary needs a timeout, a retry rule and a way to ask "did that happen?" later. The lab has none of these, because it shows only the shape of the problem.

*Review checklist.*

- Is every component and every flow named on the diagram?
- Is the boundary drawn, and does it say who owns each side?
- Does each arrow have a timeout?
- Can the sender learn the true state of a payment after an error?
- Is the receipt step separate and repeatable?
- Does a failure after the ledger leave a record that someone can find?

*Failure stories.* Amina's payment is a teaching case and not a report of a real event. In the lab, the one failure that moves money, `paid_but_no_receipt`, is also the one most likely to make her pay twice.

*Further reading.* [Chapter 9](ch:9) on messages between components and on retries, [Chapter 11](ch:11) on fault tolerance, and the glossary at the back of the book.

## F1.11 Summary: Draw the boundary, name every flow, expect every failure

- A system is parts, a boundary and the flows between them.
- Draw the boundary yourself and list what crosses it.
- Every arrow hides a chain of steps, and each step can fail.
- A feedback loop steadies a system when it shrinks a gap and runs away when it widens one.
- A failure after the money moves is worse than one before, because it hides the proof.
