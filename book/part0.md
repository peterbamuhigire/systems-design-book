# Part 0: Foundations

This part is for readers who are new to computers, to programming or to how software is built. If you already work as a developer, skip to Chapter 1 and return when a word or a sum is new.

![A woman sits at a wooden table in a yard under a mango tree. Her finger rests on an orange circle, the first of a chain of simple shapes joined by arrows on a long sheet of paper. A laptop stands open beside the sheet.](../figures/illustrations/out/part0.svg)

**Opening picture.** Start at the first shape and follow the line. Each idea in this part needs only the ones before it.

*The problem.* Every later chapter takes a few ideas for granted: what a system is, how a computer does its work, how a message crosses the internet, and how to read a little Python and a little maths.

*The ordering principle.* The chapters run from the idea of a system, to the machine, to the network, to the data, to your tools, to the code, to the sums. Each one needs only the ones before it.

*The map.*

| Chapters | What they cover |
| --- | --- |
| F1 to F2 | What a system is and how systems get built |
| F3 to F5 | How a computer works, how the internet carries a request, how data is kept |
| F6 to F9 | Your tools, Python, and how to run and read the labs |
| F10 | The sums you need |

*At the end of this part* you can run a lab, read the numbers it prints and follow every later chapter. Each chapter has a lab; run it before you go on.

## Chapter F1: What a system is

*Needs: nothing. You will meet: system, boundary, component, input, output, flow, interface, feedback loop, failure. Time: about 1 hour to read, 30 minutes for the lab.*

![In a small Ugandan shop a woman and an older shopkeeper stand on either side of the counter. Each frowns at a phone: hers a smartphone, his a keypad phone. A bag of sugar and a loaf of bread wait on the counter between them.](../figures/illustrations/out/f1.svg)

**Opening picture.** One sale, two phones. Neither the customer nor the shopkeeper can tell whether the money has moved, so the sugar and bread wait.

### F1.1 The problem: A payment that leaves the sender's phone can still fail somewhere she cannot see

Amina sends 5,000 shillings from her phone to a shop till. She taps "Send" and waits. Nothing happens for ten seconds. Then she sees an error. Did the money leave her account? She does not know. The shop owner does not know either. Both of them phone the support desk.

Behind that one tap sit several parts that pass the request along: the app, the network, the mobile-money service, the ledger that keeps the balances, and the service that sends the receipt. If any one of them stops, Amina sees something different. Four of those five failures leave her money safe. The fifth takes her money and hides the proof.

This chapter names those parts, follows the payment through them and then breaks each one in turn. What does Amina see each time, and has her money moved?

### F1.2 Learning goals: Name the parts of a system and predict what a failure looks like

By the end of this chapter you will be able to:

- Name the parts, the boundary, the inputs, the outputs and the flows of a system described in a story.
- Trace one mobile-money transfer from the sender's phone to the ledger and list every hand-off.
- Explain a feedback loop and give one example that steadies a system and one that runs away.
- Predict what happens to the money and to the person who sent it when one part fails.

### F1.3 Core ideas: A system is parts, a boundary and the flows between them

**System.** A set of parts that work together to do something that no part does alone. A market stall chain is a system. A grower picks tomatoes, a carrier brings them to town, a stall holder sells them and a buyer takes them home. Remove the carrier and the buyer gets no tomatoes, though every other part is fine.

**Component.** One part of a system that you can name and point at. In the stall chain the carrier is a component. In Amina's payment the ledger is a component.

**Boundary.** The line that separates the system from everything else. Inside the line are the parts you design and are answerable for. Outside the line is the environment: the people, the other systems and the weather you do not control. You draw the boundary yourself, and you can draw it in more than one place. Draw it around the mobile-money company and Amina's phone is outside. Draw it around the whole payment and her phone is inside. Decide where it goes before you start, because everything outside the line is something you must expect and cannot command.

**Input and output.** An input is something that crosses the boundary into the system. An output is something that crosses it going out. For the mobile-money service, an input is "send 5,000 shillings from this phone to that till". An output is "payment done" or "payment refused". Figure F1.2 draws one system with its boundary, its inputs and its outputs. In words: the components stand inside a dashed line, which is the boundary. An arrow that crosses the line on its way in is an input, and an arrow that crosses it on its way out is an output.

**Flow.** The movement of something between two components: a message, a sum of money or a file. Every arrow in a diagram of a system is a flow. Each arrow also needs a name for what it carries and a direction. Figure F1.1 draws the five flows of Amina's payment.

![Four parts stand in a row: Amina's phone app, the mobile network, the mobile-money service and the ledger. Numbered arrows 1 to 3 join them. Arrow 4 leads from the ledger down to the fifth part, the notification, and arrow 5 carries its SMS to both phones. A request lost at arrow 1, 2 or 3 has moved no money. A failure at arrow 4 or 5 comes after the money has moved, and only the proof is lost.](../figures/part0/figure_f1_1.svg)

**Figure F1.1.** Mobile-money transfer from phone to ledger. A failure at arrows 1 to 3 moves no money; a failure at arrows 4 and 5 loses only the proof. Figure G.1 explains the shapes and arrows. Source: section F1.4.

**Interface.** The agreed way for one component to ask another for something. The ledger's interface might say: "give me two account numbers and an amount in whole shillings, and I will tell you whether the money moved". A component that follows its interface can be replaced by another one that follows the same interface, and the parts around it do not notice.

![A dashed boundary holds three components: the app, the payment service and the ledger, joined by arrows. An arrow labelled input, send 5,000, enters from a customer on the left. An arrow labelled output, done or refused, goes back to the customer. The mobile network, the bank and the power supply stand outside the boundary: they are the environment.](../figures/part0/figure_f1_2.svg)

**Figure F1.2.** A system, its boundary, inputs and outputs. Everything inside the dashed line is ours to change; everything outside it can fail without asking us. Source: section F1.3.

**Feedback loop.** A chain in which the output of a system comes back to change its input. There are two kinds, and the difference matters. A loop that shrinks a gap steadies the system. A loop that widens a gap makes it run away. Figure F1.3 shows both with the same shape of drawing. In words:

- A room thermostat steadies. The room gets too hot, the thermostat switches the heater off, the room cools and the thermostat switches it on again. The gap between the room and the target stays small.
- A queue at a payment service can run away. The service slows down, so users press "Send" again, so the service gets more requests, so it slows down further. Each turn of the loop makes the next one worse.

![Two rings of four boxes, each read clockwise. Left, a thermostat: the room is too hot, the heater goes off, the room cools, the heater comes on, and back to the start; the gap to the target stays small. Right, a payment service: the service slows, users press Send again, more requests arrive, the queue grows, and the service slows further; each turn is worse.](../figures/part0/figure_f1_3.svg)

**Figure F1.3.** A feedback loop that steadies and one that runs away. Follow each ring round once: on the left the gap closes, and on the right each turn makes the next one worse. Source: section F1.3.

**Failure.** The moment a component stops doing what its interface promises. A failure is not the same as a mistake: a disk that wears out and a network cable that someone cuts are failures that nobody made on purpose. Designers expect failures. The skill is to know in advance what each failure looks like from the outside.

*Takeaway.* Draw the boundary first, name every flow with what it carries, and expect each part to fail in a way you can describe from outside.

### F1.4 Worked example: Five parts, five arrows and what each failure hides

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

### F1.5 Trade-offs: Where you draw the boundary decides what you can promise

Drawing the boundary tightly gives you less to design and more to depend on. Drawing it widely gives you more control and more to build.

- *Tight boundary (the service only).* You gain: A small system you can test fully. You pay: You rely on phones and networks you do not run. Choose this when the case is: a team that owns one service.
- *Wide boundary (phone to ledger).* You gain: One owner for the whole experience. You pay: More parts, more failures, more people. Choose this when the case is: a product team that is answerable for the customer.
- *One large component.* You gain: Few hand-offs, few arrows to fail. You pay: One failure takes everything down. Choose this when the case is: a first version of a small system.
- *Many small components.* You gain: Each can fail and be fixed alone. You pay: Every arrow is a new place to fail. Choose this when the case is: a system that must keep running while parts change.

### F1.6 Common mistakes: Four ways to misread a system

- *Drawing boxes and no arrows.* The symptom is a diagram that lists parts but cannot tell you what happens when one stops. The fix is to draw every flow and name what it carries.
- *Forgetting the environment.* The symptom is a design that works on a test network and fails in a village with weak signal. The fix is to list every input that crosses the boundary and ask who controls it.
- *Treating an arrow as instant and safe.* The symptom is code that never handles a timeout. The fix is to list connect, send, wait and confirm for each arrow, as in Table F1.1.
- *Counting a repeat as new.* The symptom is a second payment after the first one succeeded, because the sender saw an error. The fix is to design for a failure after the ledger, so that the sender can learn the true state.

### F1.7 The lab: Trace a transfer and switch off one part

*Goal.* Run a toy transfer, then switch off each part in turn and read what Amina sees.

*Setup.* Python 3.11 or later, no extra packages. If you have never opened a terminal or installed Python, work through Chapter F6 first. The code is `labs/f01_system/transfer.py`. Money is a whole number of minor units (the smallest whole pieces of a currency), so 5,000 shillings is the whole number 5000.

*Steps.*

1. Open a terminal in the folder that holds the repository.
2. Run `python -m labs.f01_system.transfer`.
3. Read the first trace. Every part says `ok` and the ledger changes by 5000.
4. Read the five traces that follow. In each, one part says `FAILED` and the later parts do not run.
5. For each failed part, write down what Amina sees and whether money moved. Check your answers against the output below.
6. Run the command a second time. The output is the same, because the lab has no randomness.

*Results to expect.* With every part working, the outcome is `ok` and the ledger change is 5000. The other five traces each end in an outcome line. Side by side, the five outcomes are:

```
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

### F1.8 Exercises: Recall the terms, trace a system, change the design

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

### F1.9 Design record: A failure-mode table for the transfer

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

### F1.10 Notes for practitioners: Hand-offs, timeouts and receipts in production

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

*Further reading.* Chapter 9 on messages between components and on retries, Chapter 11 on fault tolerance, and the glossary at the back of the book.

### F1.11 Summary: Draw the boundary, name every flow, expect every failure

- A system is parts, a boundary and the flows between them.
- Draw the boundary yourself and list what crosses it.
- Every arrow hides a chain of steps, and each step can fail.
- A feedback loop steadies a system when it shrinks a gap and runs away when it widens one.
- A failure after the money moves is worse than one before, because it hides the proof.

## Chapter F2: How systems get built

*Needs: Chapter F1 (a system has parts, a boundary and failures). You will meet: lifecycle, stakeholder, requirement, testable requirement, quality attribute, target, decision record, essential complexity, accidental complexity. Time: about 1.5 hours to read, 45 minutes for the lab.*

![Inside a school office a bursar sits at her desk and looks at a screen that has stopped halfway, with an hourglass on it. Through the wide window behind the desk a line of parents waits outside, each holding up a phone.](../figures/illustrations/out/f2.svg)

**Opening picture.** Hundreds of parents try to pay in the same hour, and the page is slow. Nobody ever agreed how fast "quick" had to be.

### F2.1 The problem: A client who says "make it nice" cannot say when the work is done

A school asks a small team to build a way for parents to pay fees by phone. The bursar writes five wishes on a sheet. Payment should be quick. It must not lose anybody's money. Parents should get proof. It should work on the last day of term. The school should see an up-to-date list.

The team builds for six weeks. On the last day of term, 600 parents try to pay in one hour. The page is slow, a few payments are missing from the list and the bursar says it is not what she asked for. The team says it is quick. She says it is not. Nobody can settle the argument, because "quick" never had a number.

How do you turn a wish like "quick" into a sentence that a test can pass or fail? This chapter does it for all five.

### F2.2 Learning goals: Turn wishes into tests and record the choices

By the end of this chapter you will be able to:

- Describe the stages of the lifecycle and the gates between them.
- Name the stakeholders of a system and say what each needs.
- Rewrite a vague wish as a requirement that a test can pass or fail.
- State a quality as a number with a target and a way to measure it.
- Write a decision record with options, a choice and a reason.
- Judge code from a tool by the checks you run before you trust it, and say how a designer reads this book.

### F2.3 Core ideas: Stages, people, tests and recorded choices

**Lifecycle.** The series of stages that a piece of software passes through from idea to retirement. Figure F2.1 draws a simple one: understand the need, specify it, design, build, test, release, operate. In words: seven stages run from top to bottom, and beside each one stands the deliverable that the stage must produce. Each stage before the last ends at a gate. The gate asks whether the deliverable is good enough, and it either accepts the work or sends it back. A requirements list is the deliverable of the second stage. A tested build is the deliverable of the fifth.

![Seven stages run down the left: understand, specify, design, build, test, release and operate. An arrow leads from each to the deliverable it must produce: the need, a requirements list, a design, code, a tested build, a release and a running service. After each of the first six deliverables a diamond marks a gate. A gate that accepts the work opens the next stage; a gate that refuses it sends the work back to the same stage.](../figures/part0/figure_f2_1.svg)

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

**Target.** A number that says how good is good enough, plus a measure that says how you will check it. Speed becomes "95 parents in 100 finish in under 30 seconds". The measure is the 95th percentile of the time from tap to confirmation, and the target is 30 seconds. A percentile is the value that a stated share of the readings do not exceed; Chapter F10 explains it fully.

**Decision record.** A short note that says what you chose, what else you considered and why. It lists at least two real options and one more: do nothing. It names what would make you change your mind. A year later, when someone asks why the system takes mobile money and not cards, the record answers in one minute.

Designers also separate two kinds of difficulty.

**Essential complexity.** Difficulty that belongs to the problem itself: parents pay different amounts at different times, and the rules cannot be made simpler.

**Accidental complexity.** Difficulty that comes from the way we chose to build: a tool that needs ten steps where two would do.

Remove accidental complexity. Respect the essential kind.

Read code before you trust it. Run it, change one number and check that the output changes in the way you predicted. This rule applies to code that you write, code in this book and code produced by a tool that writes code for you. Make it run, make it right, then make it fast, and check each step.

*Takeaway.* Turn each wish into a test with a number, record each choice with its reason, and run the code before you trust it.

### F2.4 Worked example: Five wishes become five requirements and one decision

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

### F2.5 Trade-offs: Precise requirements cost effort and save arguments

- *Write testable requirements first.* You gain: An end to arguments about "done". You pay: Hours of talking with the client. Choose this when the case is: any work that someone will pay for.
- *Start building and clarify later.* You gain: Early progress you can show. You pay: Rework when the client sees it. Choose this when the case is: a small experiment you will throw away.
- *Strict gates at each stage.* You gain: Faults found early, when they are cheap to fix. You pay: Slower stages. Choose this when the case is: money, health or safety systems.
- *Light gates.* You gain: Fast delivery. You pay: Faults found late. Choose this when the case is: prototypes and internal tools.

### F2.6 Common mistakes: Five ways a brief goes wrong

- *Writing a quality with no number.* The symptom is a team and a client who each think they are right. The fix is to give every quality a measure and a target.
- *Asking only the user.* The symptom is a system that the operator cannot keep running. The fix is to list all five stakeholders in Table F2.1 and ask each one.
- *Skipping the decision record.* The symptom is a new developer who undoes a choice without knowing why it was made. The fix is to write four lines: the options, the choice, the reason and the revisit rule.
- *Listing only the options you like.* The symptom is a record that shows one real option. The fix is to include "do nothing" every time.
- *Trusting code because it runs.* The symptom is a payment function that works when nothing goes wrong and loses money on a timeout. The fix is to read it and test the failure cases first.

### F2.7 The lab: Turn five wishes into five tests and one record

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

### F2.8 Exercises: Recall the words, test a wish, record a choice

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

### F2.9 Design record: A requirements table and a decision record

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

### F2.10 Notes for practitioners: Requirements, gates and decisions in production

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

*Further reading.* Chapter 77 on writing requirements and Chapter 78 on decision records. Appendix A holds the templates used in this chapter.

### F2.11 Summary: Give every wish a number and every choice a record

- A lifecycle is a series of stages, and each stage before the last ends in a gate.
- Name the stakeholders: the payer, the user, the operator, the maintainer and the regulator.
- A testable requirement has a verb and a number.
- A quality is a number with a target and a way to measure it.
- Write down what you chose, what else you considered and what would change your mind.

## Chapter F3: How a computer does work

*Needs: Chapter F1 (a system has parts, flows and failures); Chapter F2 (a quality is a number with a target). You will meet: processor, core, memory, disk, cache, bit, byte, hexadecimal, latency, UTF-8, thread, race condition, lock. Time: about 2 hours to read, 1 hour for the lab.*

![Behind a shop counter a woman and a man reach into the same open till drawer at the same moment. Both look up at the one display above it, and the man taps its edge.](../figures/illustrations/out/f3.svg)

**Opening picture.** Both cashiers read the same total, and each adds one sale to it. The drawer gains two sales, but the display will remember only one.

### F3.1 The problem: A computer is fast at some things and very slow at others

Two cashiers share one till drawer. The shop counts 200 sales in a morning, 100 for each cashier. At closing, the display shows the takings for only 100 sales, although the drawer holds the money for all 200. Neither cashier made an arithmetic mistake. Each one looked at the total on the display, added a sale and wrote the new total back. Each time, both looked before either wrote.

The same thing happens inside a computer. Two parts of one program can read the same number, change it and write it back at the same moment, so one change erases the other. A second problem is the time that each step takes. Reading a number from memory takes about a hundred nanoseconds, and a nanosecond is a billionth of a second. Reading it from a disk takes a thousand times longer, and reading it over a network takes longer still.

How long does each part of a computer take, and how do two workers who share one number lose an update? This chapter measures the first and replays the second step by step.

### F3.2 Learning goals: Name the parts, count in bytes, order the costs and show a race

By the end of this chapter you will be able to:

- Name the parts of a computer and say what each is for.
- Convert between bits, bytes, binary and hexadecimal, and between byte units.
- Order memory, disk and network by access time and give each a rough number.
- Explain how a race between two threads loses updates, and fix it with a lock.
- Name three other ways that threads can fail, in one line each.

### F3.3 Core ideas: Each part of a computer sits at a different distance and a different cost

**Processor.** The part of a computer that carries out instructions. Modern processors hold several cores.

**Core.** One unit inside the processor that can follow one stream of instructions at a time. A processor with four cores can do four things at once.

**Memory.** Holds the data that the processor is working on now. It is fast, it is small and it forgets everything when the power goes off.

**Disk.** Holds data for the long term. It keeps its contents without power, it is large and it is slow.

**Cache.** A small, fast store that keeps a copy of data that was used lately, so the next request for it is quick. A computer has caches at several levels, and so do the systems in later chapters.

Think of a desk. The notepad on the desk is the cache. The drawer is memory. The filing room down the corridor is the disk. The post that goes to another town is the network. Figure F3.1 draws the same picture without the cache: the processor on the left, at the desk, and the other parts at growing distances from it.

**Latency.** The time one request takes from the moment it is sent to the moment its answer arrives. For the parts of a computer, it is the time to read or write one item. Table F3.1 gives round figures for each part and scales them to human time. The scale is one nanosecond of machine time as one second of human time. The figures are round numbers for teaching, from the lab, and they vary by machine.

**Table F3.1.** Access times scaled to human time

| Part | Time in nanoseconds | Scaled: 1 ns is 1 s | What it is like |
| --- | --- | --- | --- |
| Memory | 100 | 100 seconds | Opening a drawer |
| Disk | 100,000 | About 1.2 days | Walking to the filing room and back |
| Network | 500,000 | About 5.8 days | Waiting for the post |

Memory is a thousand times faster than disk in this table, and disk is five times faster than the network. Notice the jumps. They are why every later chapter on caching, replication and speed spends so much effort on keeping data close.

![A row of four parts read from left to right. The processor is on the left. Memory is nearest at about 100 nanoseconds, the disk is next at about 100,000 nanoseconds and the network is farthest at about 500,000 nanoseconds. Under each is its place in the desk story: the desk, a drawer, the filing room down the corridor and the post to another town.](../figures/part0/figure_f3_1.svg)

**Figure F3.1.** Processor, memory, disk and network. Each step to the right costs far more time than the one before it, which is why programs keep what they need close by. Source: section F3.3.

Figure F3.2 shows the three times as dots. The distance from left to right is the time in nanoseconds, and each mark on that axis is ten times the mark before it. An axis like this is called a log scale.

![A dot chart on a log scale of nominal times in nanoseconds: memory 100, disk 100,000 and network 500,000. Disk is 1,000 times slower than memory and the network is 5 times slower than disk. These are the lab's nominal values, not a measurement of the reader's machine.](../figures/part0/figure_f3_2.svg)

**Figure F3.2.** Access times for memory, disk and network on a log scale (nominal lab values). Each mark on the axis is ten times the one before it, so a small gap in the drawing is a large gap in time. Source: section F3.7.

**Bit and byte.** A bit is one binary digit, a 0 or a 1. A byte is eight bits. A byte can hold 256 different values, from 0 to 255.

**UTF-8.** The common way to turn text into bytes, because text is stored as numbers. A plain English letter takes one byte. A letter with an accent, such as the é in "café", takes two. A symbol from another script may take three or four. That is why a name with accents is longer in bytes than it looks.

**Hexadecimal.** A way to write numbers in base 16, with the digits 0 to 9 and the letters a to f. One hexadecimal digit stands for four bits, so two digits stand for one byte. The number 255 is `ff` in hexadecimal and `11111111` in binary. Programmers use it because it is short and lines up with bytes.

To convert a number below 256 by hand, divide it by 16. The answer is the first digit and the remainder is the second, with a to f standing for 10 to 15. For 90, the answer is 5 and the remainder is 10, so 90 is `5a`. Now write each digit as four bits, worth 8, 4, 2 and 1. The 5 is 4 + 1, or `0101`, and the a is 8 + 2, or `1010`. So 90 is `01011010` in binary.

Units of bytes come in two families. A kilobyte (KB) is 1,000 bytes. A kibibyte (KiB) is 1,024 bytes. A megabyte (MB) is 1,000,000 bytes and a mebibyte (MiB) is 1,048,576. A gigabyte (GB) is 1,000,000,000 bytes and a gibibyte (GiB) is 1,073,741,824. Disk makers use the first family, and many operating systems show the second. When a number matters, check which one is meant.

**Thread.** One stream of work inside a running program. A program with two threads does two things at the same time, or seems to. Threads share the program's memory, and that is where the trouble starts.

**Race condition.** A fault in which the result depends on which thread runs first. In the till story, two cashiers read the same total, each adds one sale and writes it back. The first write is erased by the second. This is a lost update, and it gives no error. Figure F3.3 draws the interleaving, which is the order in which the steps of the two threads mix. In words: thread A reads 0, thread B reads 0, A writes 1, B writes 1, and the counter reads 1 after two additions.

![Three columns with time running down the page: thread A, the shared counter and thread B. The counter starts at 0. Step 1, A reads 0. Step 2, B reads 0. Step 3, A writes 1. Step 4, B also writes 1, over the top of A's. The counter ends at 1 after two additions, and no error is raised.](../figures/part0/figure_f3_3.svg)

**Figure F3.3.** Two threads, one counter: a lost update. Both threads read 0 before either writes, so two additions leave the counter at 1. Source: section F3.4.

**Lock.** A device that lets one thread at a time work on a shared number. A lock fixes the race. Thread A takes the lock, reads, writes and releases it. Thread B waits for the lock and then does the same. The count ends at 2.

Locks bring their own failures. In a deadlock, two threads each hold one lock and wait for the other's, and neither moves. In a livelock, threads keep changing state to be polite and make no progress. In starvation, one thread never gets its turn because others always go first. All three, and the lost update, appear again in Chapter 4.

*Takeaway.* Keep data close, count in bytes, expect the far parts to be slow, and guard anything that threads share with a lock.

### F3.4 Worked example: Two threads add 100 each and the lock saves 100 updates

Two threads each add 1 to a shared counter 100 times. The right total is 200.

1. *Unsafe version.* In each round both threads read the counter before either writes. Both read the same value and both write that value plus 1, so two additions add only 1.
2. *Count the loss.* After 100 rounds the counter reads 100. The other 100 updates are lost.
3. *Safe version.* Each thread takes the lock, reads the counter, adds 1, writes it back and releases the lock. The additions happen one at a time.
4. *Count again.* After 200 additions the counter reads 200.

The lab forces the bad interleaving with a barrier, a point where each thread waits until the other arrives. That is why the unsafe run gives 100 every time. A real race is much less tidy: it fails on some runs and not on others, which is why it is so hard to find.

*Try it with.* Let each thread add 1 fifty times and not 100. What total does the unsafe version give, and what does the safe version give?

### F3.5 Trade-offs: Speed and safety pull in opposite directions

- *Keep data in memory.* You gain: Reads in about 100 ns. You pay: Loses data at power cut; costs more per byte. Choose this when the case is: data you can rebuild, such as a cache.
- *Keep data on disk.* You gain: Survives power loss; cheap. You pay: About 1,000 times slower than memory. Choose this when the case is: records you cannot lose.
- *Read over the network.* You gain: Reaches data on other machines. You pay: Longest wait; can fail. Choose this when the case is: data that must be shared.
- *One thread, no lock.* You gain: No lost updates; simple. You pay: One core does all the work. Choose this when the case is: small programs.
- *Many threads with a lock.* You gain: Uses all cores. You pay: Waiting, deadlock risk. Choose this when the case is: programs with heavy work that can be split.

### F3.6 Common mistakes: Five ways to misjudge a computer

- *Treating memory, disk and network as equally fast.* The symptom is a program that reads from a file inside a loop and runs a thousand times slower than expected. The fix is to read once, keep the data in memory and compare the times in Table F3.1.
- *Mixing KB and KiB.* The symptom is a file of 1 GiB that does not fit in a space of 1 GB. The fix is to state which unit you mean.
- *Measuring once.* The symptom is a timing that changes every run. The fix is to repeat the measurement and report the median.
- *Sharing a number between threads with no lock.* The symptom is a total that is sometimes too small and never gives an error. The fix is to guard every shared write with a lock.
- *Counting characters as bytes.* The symptom is a name with an accent that is cut in the middle of a letter. The fix is to count bytes in UTF-8 and cut only at character boundaries.

### F3.7 The lab: Time the parts of your machine and make two threads race

*Goal.* Print the scaled access times, time memory, disk and a network round trip on your own machine, and then make two threads race on one counter and fix it with a lock.

*Setup.* Python 3.11 or later, no extra packages, no internet. The costs code is `labs/f03_computer/costs.py` and the race code is `labs/f03_computer/races.py`. The network test uses a loopback connection, which stays inside your machine.

*Steps.*

1. Run `python -m labs.f03_computer.costs`. Read the scaled table.
2. Run `python -m labs.f03_computer.costs --measure`. Read the median time of each part on your machine.
3. Divide the disk time by the memory time. Write the answer down. Figure F3.2 plots the book's nominal times on a log scale. Compare its shape with yours, and remember that your loopback network time may be shorter.
4. Run `python -m labs.f03_computer.races`. Read the total without a lock and with a lock.
5. Run the race again. The unsafe total is the same, because the lab forces the bad order.
6. Convert 200 to binary and hexadecimal by hand, then check it with `python -c "print(bin(200), hex(200))"`.

*Results to expect.* The scaled table prints memory 100 s, disk 100,000 s (about 1.16 days) and network 500,000 s (about 5.79 days). Measured times depend on your machine, so no fixed number is promised. Memory is at least ten times faster than disk and than the loopback network on any ordinary machine. A loopback trip never crosses a wire, so it can beat a disk write; a real wire is slower. The race prints:

```
Expected total: 200
Without a lock: 100 (updates were lost)
With a lock:    200
```

*When your result differs.* Times in seconds depend on your machine, so trust the ratios and not the digits. If memory does not beat disk by at least ten times, close other programs and run again. The race lines must match exactly, because the lab forces the order.

*Limits of the lab.* It times a small local file and a loopback connection that never leaves your machine. The write is forced out to the drive, but the read that follows may still come from memory. It cannot show a real wire, many cores under load or a cold read, which is a disk read of data that memory does not already hold. Two threads show that a race can happen, but not how often one strikes a real service.

*Check your work.* You have finished the lab when you can answer yes to each:

- [ ] I can say which of memory, disk and network was fastest on my machine and by how many times.
- [ ] I can explain why the loopback time is not a real network time.
- [ ] I can say why the unsafe total is 100 and not 200.
- [ ] My locked total is 200.

### F3.8 Exercises: Recall the costs, convert the units, change the race

*Recall*

1. Name the parts of a computer that this chapter describes, and say in a few words what each is for. What does a cache do?
2. How many values can one byte hold?
3. What is the difference between a deadlock and a livelock? Name one other concurrency failure in one line.

*Apply*

4. Write 200 in binary and in hexadecimal. Then say how many bytes the word "café" takes in UTF-8.

*Extend*

5. Change the race so that three threads add 100 each. Predict the unsafe total before you run it, then the locked total.
6. A program reads 1,000 records from disk one at a time and then does the same from memory. Using Table F3.1, estimate how many times longer the disk version takes.

*Write your own*

7. Find a total that two people update, such as a stock card in a shop. Write the four steps, in order, by which they lose an update. Then add a lock, which may be a rule, and show that the final total is right.

The answers are under Chapter F3 in the free answers book, *Systems Design by Doing: Answers to the Questions*. Each states the answer, then the common wrong answer and why it is wrong.

### F3.9 Design record: A cost table for one machine

This record decides what to keep in memory and what to guard with a lock. It is a **capacity estimate** (template in Appendix A) cut down to one machine. Two rows of Table F3.2 settle it: one disk access costs as much as 1,000 memory accesses, and the unguarded counter kept only 100 of 200 updates.

**Table F3.2.** Cost table and race result for one machine

| Item | Value | Basis |
| --- | --- | --- |
| Memory access | 100 ns | assumption (round figure for teaching) |
| Disk access | 100,000 ns | assumption (round figure for teaching) |
| Network access | 500,000 ns | assumption (round figure for teaching) |
| Disk against memory | 1,000 times | 100,000 / 100 |
| Counter without a lock | 100 of 200 | from the lab, forced interleaving |
| Counter with a lock | 200 of 200 | from the lab |

For your own machine, replace the first three values with the medians that `--measure` printed. Change their basis to "measured", with the date and the name of the machine. Then work out the fourth row again, because your ratio will differ.

### F3.10 Notes for practitioners: Cache levels, encodings and locks in production

Skippable on a first reading.

*Production realities.* Real computers have several cache levels between the processor and memory, and the figures in Table F3.1 are round. Measure your own machine before you plan from it. Treat any timing that you did not measure as an assumption. Locks cost time and must be held for as short a period as possible.

*Review checklist.*

- Is every number that was not measured marked as an assumption?
- Does the code read from disk or the network inside a loop?
- Is every shared write guarded by a lock or by another safe method?
- Are locks always taken in the same order?
- Does any text handling assume one byte per character?
- Is the unit stated whenever a size is given, KB or KiB?

*Failure stories.* The two-cashier story is a teaching case. Chapter 4 cites a published study of the same fault in real web applications, where a check and a write that are not one step let two requests through together.

*Further reading.* Chapter 4 on transactions, Chapter 14 on caching and Chapter 81 on money. Appendix D lists the numbers every designer carries.

### F3.11 Summary: Keep data close and guard what threads share

- Memory is fast, and disk and network are a thousand times slower or more.
- A bit is 0 or 1, a byte is eight bits and hexadecimal writes a byte in two digits.
- Check whether KB or KiB is meant.
- Two threads that share a number can lose an update without any error.
- A lock makes the updates happen one at a time.

## Chapter F4: How the internet carries a request

*Needs: Chapter F1 (a system has parts and flows); Chapter F3 (latency and bytes). You will meet: client, server, Internet Protocol (IP) address, port, Domain Name System (DNS), Transmission Control Protocol (TCP), Transport Layer Security (TLS), HyperText Transfer Protocol (HTTP), method, header, status code, JSON. Time: about 2 hours to read, 1 hour for the lab.*

![A father sits on a wooden bench on the veranda of his home with a school bag beside him. He holds up a phone that shows only an empty circle. Far away, a phone mast stands on a hill.](../figures/illustrations/out/f4.svg)

**Opening picture.** The circle turns and says nothing. The fault could be here, at the mast or at the school, and each needs a different answer.

### F4.1 The problem: A parent taps "check balance" and the page does not load

A parent opens the school's app to see a child's fee balance. The screen spins for ten seconds and then says "Something went wrong". The parent cannot tell what failed. The phone may have no signal. The school's name may not have been found. The school's computer may be down, or it may be turning away callers because too many are asking at once.

Each of those causes needs a different reaction. A parent with no signal should move to a better spot. A school with a crashed computer should be told. An app that is being turned away should wait and ask again. To react well, you must know the steps that one request goes through and what each step can say back.

What happens between the tap and the page, and which code in the reply tells the app to wait, to ask again or to stop?

### F4.2 Learning goals: Follow a request, read an address and read the reply

By the end of this chapter you will be able to:

- Follow one web request from a browser to a server and back, naming each step.
- Read an IP address, a port and a URL.
- Say what DNS, TCP and TLS each add to the time of a first visit, in one sentence each.
- Read a raw HTTP request and reply and name the method, the headers, the status code and the body.
- Explain why 404, 429 and 503 differ and what a client should do on each.

### F4.3 Core ideas: A request is a short text message that crosses four steps first

**Client and server.** A client is a program that asks for something. A server is a program that waits for asks and answers them. A browser is a client. The school's computer is a server. One machine can be both, as you will see when the lab runs both on your own computer.

Think of the post. You write a letter and the post office carries it to a street address. The building has many flats, so the letter also carries a flat number. If you only know the name of the person, you look the address up in a directory. For a letter that matters, you pay for a registered letter, so that both ends know it arrived. You also seal it in an envelope, so that no one in between can read it. Each part of that story has a counterpart on the internet.

**IP address.** The number that names one machine on a network, as a street address names one building. An address such as `192.168.1.20` is four numbers from 0 to 255. The address `127.0.0.1` is special. It always means "this machine", and traffic sent to it never leaves the machine. The lab uses it so that nothing goes out over the internet.

**Port.** A number that picks one program on a machine, as a flat number picks one home in a building. A web server usually listens on port 80 for plain requests and port 443 for secure ones. A web address is also called a URL, short for Uniform Resource Locator. It can name a port after a colon, as in `http://127.0.0.1:8000`.

**DNS.** The Domain Name System, which turns a name such as `school.example` into an IP address. It is the directory. Your browser asks it first, because people remember names and machines need numbers.

**TCP.** The Transmission Control Protocol, which opens a connection between two machines and makes sure that every byte arrives, in order, or tells you that it did not. It is the registered letter. Opening a connection costs one round trip, which is the time for a message to go across and come back.

**TLS.** Transport Layer Security, which scrambles the bytes on the wire so that only the two ends can read them, and proves that the server is the one the address says. It is the sealed envelope. It costs one or two more round trips for its handshake.

Put the four steps in order. The browser asks DNS for the address. It opens a TCP connection to that address and port. It runs the TLS handshake. Only then does it send the request. Figure F4.1 draws this path. Each step takes time, which is why a first visit to a site is slower than the second.

![Three columns with time running down the page: the browser, the DNS server and the web server. Step 1, the browser asks DNS for the address of school.example and gets an IP address. Step 2, it opens a TCP connection to the web server. Step 3, the two agree keys in the TLS handshake. Step 4, it sends GET /balance/amina and the reply comes back. Steps 1 to 3 are set-up; no part of the page moves until step 4.](../figures/part0/figure_f4_1.svg)

**Figure F4.1.** Path of one request from browser to server and back. The first three steps only prepare the way; the page itself moves in step 4. Source: section F4.3.

**HTTP.** The HyperText Transfer Protocol, the set of rules for the request and the reply that cross the connection. In version 1.1, which this chapter uses, both are plain text with a fixed shape. A request has a start line, some header lines, a blank line and sometimes a body. A reply has a status line, header lines, a blank line and a body.

**Method.** The first word of a request, which says what the client wants done. `GET` means read this. `POST` means create or send this. `PUT` replaces something and `DELETE` removes it. A `GET` must not change anything on the server, so it is safe to repeat.

**Header.** One line of extra information, written as a name, a colon and a value. `Accept: application/json` tells the server what kind of body the client can read. `Content-Length: 45` says how many bytes the body holds. `Retry-After: 30` tells the client to wait thirty seconds.

**Status code.** A three-digit number at the top of a reply that says what happened. The first digit gives the family. A 2 means success. A 3 means look somewhere else. A 4 means the request was wrong, so repeating it unchanged will not help. Code 429 is different: it asks the client to wait. A 5 means the server failed, so trying again later may help. Table F4.1 lists the codes that this chapter uses.

**Table F4.1.** Common HTTP status codes and what a client does

| Code | Name | Meaning | What a client does |
| --- | --- | --- | --- |
| 200 | OK | The request worked | Read the body |
| 404 | Not Found | Nothing lives at this address | Stop and fix the address |
| 429 | Too Many Requests | You are asking too often | Wait as long as `Retry-After` says, then retry |
| 503 | Service Unavailable | The server cannot answer now | Retry later, with longer waits each time |

**JSON.** JavaScript Object Notation, a text format for data. It writes a set of named values inside curly braces, as in `{"student": "amina", "balance_minor": 120000}`. Many web services send their data this way, because people and programs can both read it. The name `balance_minor` follows the book's rule that money is a whole number in minor units, so 120000 is 1,200.00 when the minor unit is one hundredth of the currency.

*Takeaway.* A request crosses four steps before it is read, so read the status code first and retry only when the code says the fault may pass.

### F4.4 Worked example: One fee-balance request, line by line

The school keeps a fee balance for each student. The app asks for the balance of a student named amina. Figure F4.2 labels the exchange. Read it in order.

![Two blocks of plain text, one above the other, with each line named on the right. The request holds the start line GET /balance/amina HTTP/1.1, two header lines and the blank line that ends the headers. The reply holds the status line HTTP/1.1 200 OK, two header lines, a blank line and a JSON body with the balance of 120000 minor units.](../figures/part0/figure_f4_2.svg)

**Figure F4.2.** A raw HTTP request and reply, labelled. The blank line is what tells the program reading the text that the headers have ended. Source: section F4.4.

The browser has the address `http://school.example/balance/amina`. The exchange goes like this:

1. *Name.* It asks DNS for the IP address of `school.example`.
2. *Connect.* It opens a connection to that address. On a real site the address would begin `https://` and the TLS handshake would come next.
3. *Ask.* It sends the request:

```
GET /balance/amina HTTP/1.1
Host: school.example
Accept: application/json
```

The first line is the start line. `GET` is the method. `/balance/amina` is the path, which names the thing wanted. `HTTP/1.1` is the version of the rules. The two lines after it are headers. The blank line that ends them tells the server that the request is over.

4. *Answer.* The server finds amina and answers:

```
HTTP/1.1 200 OK
Content-Type: application/json
Content-Length: 45

{"balance_minor": 120000, "student": "amina"}
```

The first line is the status line, with the status code 200. The headers say that the body is JSON and is 45 bytes long. After the blank line comes the body. The app reads `balance_minor`, divides by 100 and shows 1,200.00.

Now ask for a student who does not exist. The server answers `404 Not Found`. The request was well formed, but nothing lives at that address. Asking again will give the same answer, so the client must stop and fix the address. Ask too often and the server answers `429 Too Many Requests` with `Retry-After: 30`, so wait thirty seconds. If the server is down for repair, it answers `503 Service Unavailable` with `Retry-After: 60`. Waiting helps in both cases. Only the 404 is a mistake that waiting cannot cure.

*Try it with.* Ask for `/balance/neema` and `/balance/nobody`. Which status comes back for each, and should the client retry?

### F4.5 Trade-offs: Every extra step buys safety and costs time

- *Use a name (DNS).* You gain: People can remember the address, and the owner can move the server. You pay: One extra lookup before the first request. Choose this when the case is: every public service.
- *Use a secure connection (TLS).* You gain: No one in between can read or change the bytes. You pay: One or two extra round trips on a new connection. Choose this when the case is: anything with a login, a name or money in it, which is nearly everything.
- *Open a new connection for each request.* You gain: Simple code. You pay: The connection and handshake cost repeat every time. Choose this when the case is: rare requests.
- *Keep a connection open and reuse it.* You gain: The set-up cost is paid once. You pay: The server holds memory for each open connection. Choose this when the case is: many requests close together.
- *Retry at once on a failure.* You gain: A short blip is hidden from the user. You pay: A struggling server gets more load and may fall over. Choose this when the case is: nothing; wait first.

### F4.6 Common mistakes: Four ways to misread a reply

- *Retrying a 404.* The symptom is a client that sends the same wrong address again and again. The fix is to treat every 4xx code except 429 as "fix the request".
- *Retrying a 429 or 503 at once.* The symptom is a flood of requests that makes the overload worse. The fix is to wait for `Retry-After`, or, when it is missing, to wait a little longer after each failure.
- *Reading the body without the status.* The symptom is an app that tries to read a balance from an error message. The fix is to check the status code first.
- *Putting money in a JSON number with a decimal point.* The symptom is a balance that shows 1199.9999. The fix is to send whole numbers in minor units and name the field to say so.

### F4.7 The lab: Run a local server and read four raw exchanges

*Goal.* Start a small web server and a client on your own machine, print each request and reply, and provoke a 404, a 429 and a 503 on purpose.

*Setup.* Python 3.11 or later, no extra packages, no internet. The code is `labs/f04_internet/exchange.py`. The server listens only on `127.0.0.1`, and the operating system picks a free port, so the lab never touches a real network and never clashes with another program.

*Steps.*

1. Run `python -m labs.f04_internet.exchange`. It prints four exchanges.
2. Find the method and the path in the first line of each request.
3. Find the status line of each reply. Match each code to Table F4.1.
4. Find the `Retry-After` header in the 429 and the 503 replies. Note the two values.
5. Read the body of each reply. Find the one that has a balance in it.
6. Find the `Host` line in a request. It prints `<loopback>:<port>`, because the port changes on every run. `<loopback>` stands for `127.0.0.1` and `<port>` for the number that the system picked. Write the address as a URL, with 8000 as an example port.
7. The lab has no DNS lookup and no TLS handshake. Say what each would add to a first visit.

*Results to expect.* The four exchanges give these statuses, and the first one carries a balance in its body:

```
--- /balance/amina -> 200
  {"balance_minor": 120000, "student": "amina"}
--- /balance/nobody -> 404
  {"error": "not found"}
--- /limited -> 429
  {"error": "too many requests"}
--- /down -> 503
  {"error": "service unavailable"}
```

The 429 reply carries `Retry-After: 30` and the 503 reply carries `Retry-After: 60`. The program also prints the lines of each request and reply. It leaves out three headers that the library adds, `Accept-Encoding`, `Server` and `Date`, because they change with the day or with your version of Python. The rest is the same on every run.

*When your result differs.* The four statuses and the two `Retry-After` values must match on every run. The operating system picks a free port, so a clash is unlikely. If a reply differs, you most likely edited the server file; restore it.

*Limits of the lab.* Everything runs on one machine. The lab has no real DNS, no TLS and no distance, so it cannot show lost packets, a slow link or an expired certificate.

*Check your work.* You have finished the lab when you can answer yes to each:

- [ ] I can point to the method, the path and a header in a request.
- [ ] I can say which of the four replies a client should never retry unchanged.
- [ ] I can say how long a client waits after the 429 and after the 503.
- [ ] I can say why the lab uses `127.0.0.1`.

### F4.8 Exercises: Recall the steps, read a reply, plan a retry

*Recall*

1. What does DNS do, in one sentence?
2. What is the difference between an IP address and a port?
3. Which digit family means "the client made a mistake"?

*Apply*

4. A reply begins `HTTP/1.1 429 Too Many Requests` and has `Retry-After: 30`. Write what the client does, step by step.

*Extend*

5. A client calls a service that answers 503 twice, then 200. It waits 1 second, then 2 seconds. How long does it wait in all? If the service kept failing and the wait doubled each time, how long would the client wait after the fourth failure in a row?
6. Using Table F3.1, a first visit needs one lookup, one connection round trip and one handshake round trip on a link that takes 500,000 nanoseconds for each. Estimate the set-up time before the request is sent, in milliseconds.

*Write your own*

7. Think of an errand where you ask an office for something, such as a form or an exam result. Write the request and the reply in the shape of Figure F4.2. Write replies for 200, 404 and 429, and say what to do after each.

The answers are under Chapter F4 in the free answers book, *Systems Design by Doing: Answers to the Questions*. Each states the answer, then the common wrong answer and why it is wrong.

### F4.9 Design record: A retry rule for each status code

This **decision record** (template in Appendix A) fixes what the school's app does with each reply, so that no developer has to guess during an outage. In the lab the 429 came with a wait of 30 seconds and the 503 with 60. The 404 came with none, and so Table F4.2 tells the app to stop.

**Table F4.2.** Retry rule for the fee-balance app

| Status | Decision | Reason | Revisit when |
| --- | --- | --- | --- |
| 200 | Show the balance | The request worked | Never |
| 404 | Show "student not found"; do not retry | The address is wrong, and waiting cannot fix it | The address scheme changes |
| 429 | Wait `Retry-After` seconds, then retry once | The server asked us to slow down | The server's limit changes |
| 503 | Retry after `Retry-After` seconds, doubling the wait up to three tries | The server is down and may return | Outages last longer than one minute |

For your own client, list the codes that your service returns and set the number of tries by how long your user will wait. Three retries that start at 60 seconds and double each time take 60 + 120 + 240 = 420 seconds. A report that runs at night can wait seven minutes; a parent at a school gate will not.

### F4.10 Notes for practitioners: Timeouts, retries and certificates in production

Skippable on a first reading.

*Production realities.* Real requests also fail with no status code at all: the name does not resolve, the connection is refused or the reply never comes. Set a timeout on every call, because a call with no timeout can wait for ever. Certificates for TLS expire, and an expired one stops every client that checks it, all on the same day. Many clients retrying together after an outage can knock the server down again, so add a small random delay to each wait.

*Review checklist.*

- Does every outgoing call have a timeout?
- Does the client treat 4xx and 5xx codes differently?
- Does it honour `Retry-After`?
- Is the number of retries limited?
- Is any money sent as a decimal fraction rather than a whole number in minor units?
- Does anyone watch the expiry date of each certificate?

*Failure stories.* The "Something went wrong" screen is a teaching case: it hid a 404, a 429 and a 503 behind the same words. Chapter 5 cites published accounts from two companies of how they turn callers away under load.

*Further reading.* Chapter 5 on rate limiting, Chapter 6 on API design and Chapter 23 on proxies.

### F4.11 Summary: Know the four steps and read the code before you retry

- A first request goes through a name lookup, a connection and a handshake before any part of the page moves.
- An IP address picks a machine and a port picks a program on it.
- In HTTP version 1.1 a request and a reply are plain text: start line, headers, a blank line and a body.
- The first digit of a status code says who must act: 4 means fix the request (except 429, which means slow down), 5 means wait.
- Honour `Retry-After` and never retry a 404 unchanged.

## Chapter F5: Data and databases

*Needs: Chapter F1 (a system has parts and flows); Chapter F4 (a client asks a server). You will meet: table, row, column, primary key, foreign key, SQL, query, join, transaction, minor unit. Time: about 2 hours to read, 1 hour for the lab.*

![Six people are gathered round a table outdoors, near a mango tree. At the left the treasurer, an older woman, writes in a large open ledger. One of the five members points at the page while the others watch and wait.](../figures/illustrations/out/f5.svg)

**Opening picture.** Every deposit is in the book, a page for each member. Yet asking who has paid the least means adding up five pages by hand.

### F5.1 The problem: A savings group cannot say who has paid the least

A chama is a savings group. Five members each put money in every week. The treasurer keeps a paper ledger, a page for each member and a line for each deposit. At the end of the month, the group asks who has paid the least. The treasurer adds up five pages by hand and makes a mistake on the third.

A computer does that sum in an instant, if the data is stored in a form that it can search. A second problem is worse. When a member moves money to another member, the treasurer writes a line on one page and a line on another. If the treasurer is called away between the two lines, the ledger is wrong: money has left one page and not reached the other.

How should the treasurer's pages be stored so that the group's question has an exact answer? And how can the two-line change be made to happen in full or not at all?

### F5.2 Learning goals: Describe the tables, ask questions in SQL and keep money whole

By the end of this chapter you will be able to:

- Describe a table, a row, a column and a key.
- Write SELECT, INSERT and UPDATE statements, and join two tables, in a small SQLite database.
- Explain a transaction and say what goes wrong without one.
- Say why money is stored as whole numbers in minor units and never as a decimal fraction.

### F5.3 Core ideas: Tables hold rows, keys join them and a transaction keeps changes whole

**Database table.** A set of records of one kind, laid out as a grid. The savings group has a table of members and a table of deposits. The paper ledger had one page for each member. The database holds all the pages in two grids.

**Row.** One record in a table: one member, or one deposit.

**Column.** One named kind of fact that every row holds, such as `name` or `amount_minor`. Each row runs across the grid and each column runs down it.

**Primary key.** A column whose value is different in every row, so that it names one row and no other. The members table gives each member an `id`. Names can repeat in the world, and ids cannot.

**Foreign key.** A column that holds the primary key of a row in another table. Each deposit has a `member_id` that points to one member. The deposit does not repeat the member's name. It points to it. Figure F5.1 shows the two tables and the pointer between them.

![Two small tables. Deposits, on the left, has three rows with id, week, amount_minor and member_id. Members, on the right, has two rows with id and name. Arrows run from member_id 1 in two of the deposit rows to the member with id 1, amina, and from member_id 2 to the member with id 2, juma. id is the primary key of each table and member_id is a foreign key. The rows are three of the twenty in the lab.](../figures/part0/figure_f5_1.svg)

**Figure F5.1.** Members and deposits: two tables joined by a key. Each arrow starts at a member_id and ends at the one row whose id it repeats. Source: section F5.3.

**Source of record.** The one place whose value wins when two copies disagree. A school holds a pupil's fee balance, and the bank holds a copy from the last payment file. If they differ, the school's ledger is the source of record and the bank's copy is a copy. "One source of truth" is a goal that you work towards, not a fact: copies are made all the time, so name the source of record and check the copies against it (Chapter 81).

**SQL.** The Structured Query Language, the language that nearly every database speaks. You describe the result that you want and the database works out how to get it. The four statements to learn first are `SELECT` to read, `INSERT` to add a row, `UPDATE` to change a row and `DELETE` to remove one. Here are two of them. The first adds a member, and the second corrects the name of that member only, because `where` picks the rows to change:

```
insert into members (id, name) values (6, 'sarah')
update members set name = 'sara' where id = 6
```

**Query.** One question put to a database in SQL. This query counts the members:

```
select count(*) from members
```

This one finds how much each member has paid, smallest first:

```
select m.name, sum(d.amount_minor)
from members m join deposits d on d.member_id = m.id
group by m.id order by 2
```

The letters `m` and `d` are short names for the two tables. `group by m.id` makes one total for each member, even if two share a name, and `order by 2` sorts by the second column of the result, which is the total.

**Join.** A query step that pairs each row of one table with the matching rows of another, by comparing a foreign key with a primary key. The second query above joins members to deposits so that a name can sit beside its amounts. Without the join the deposits would show only `member_id` numbers.

**Transaction.** A group of changes that the database treats as one: either every change happens or none does. To move 1,000 from amina to juma, the database subtracts 1,000 from amina and adds 1,000 to juma. If a power cut or an error falls between the two, a transaction undoes the first change. This is called a rollback. Without a transaction the money would leave amina and never reach juma. Figure F5.2 shows the same transfer with and without a transaction. Chapter 4 defines transactions in full, with the four properties that make them safe.

![Two panels show the same transfer of 1,000 from amina to juma, with a crash between its two updates. Both start with amina at 5,000 and juma at 2,000. Without a transaction, amina is left at 4,000 and juma at 2,000, so 1,000 has vanished. With a transaction, the database rolls back and the balances are 5,000 and 2,000 again. The balances are examples.](../figures/part0/figure_f5_2.svg)

**Figure F5.2.** A transfer inside and outside a transaction. Compare the totals after the crash: 1,000 is missing on the left and nothing is missing on the right. The balances are examples. Source: section F5.3.

**Minor unit.** The smallest whole piece of a currency, such as the cent or the shilling. The book stores every amount of money as a whole number of minor units. An amount of 1,200.00 is stored as 120000 if the minor unit is one hundredth. A decimal fraction cannot hold every amount exactly, because a computer stores it in binary. In a fraction, 0.1 plus 0.2 does not equal 0.3 exactly, and tiny errors add up in a ledger. Whole numbers have no such error.

*Takeaway.* Keep each fact once, join tables by key, store money as whole minor units, and change money only inside a transaction.

### F5.4 Worked example: Six questions about five members

The group has five members and four weeks of deposits. Every amount is in minor units. The table of deposits holds twenty rows, and a member who missed a week has a deposit of 0.

You will find the six questions, the query that asks each one and its result in Table F5.1. The lab runs every query against the same fixed data, so you can check each by hand from `DEPOSITS` at the top of `savings.py`.

**Table F5.1.** Result of the savings-group queries

| Question | What the query does | Result |
| --- | --- | --- |
| How many members are there? | Counts the rows in `members` | 5 |
| What did the group collect in total? | Sums every `amount_minor` | 270000 |
| Who has paid least in total? | Joins, sums for each member, sorts | okello, 20000 |
| Who missed a week? | Joins and keeps deposits of 0 | juma, neema |
| What was the total of week 4? | Sums the deposits where `week` is 4 | 55000 |
| Who paid more than 70,000, largest first? | Joins, sums, filters and sorts | zawadi 100000, amina 80000 |

Check two by hand:

1. *Okello.* Paid 5,000 in each of four weeks, which is 20,000 in all, and nobody else paid less.
2. *Zawadi.* Paid 30,000, 25,000, 20,000 and 25,000, which is 100,000.

Now the transfers. A third table, `accounts`, holds the balance of each member, which starts as the total of their deposits. The lab tries two that must fail. The first moves more than amina has, and a rule on the `accounts` table, that a balance cannot go below zero, refuses it. The second moves 1,000 and then simulates a power cut after the first update. Both are rolled back, so the balances afterwards are the balances before. An amount that is zero, negative or not a whole number is refused before anything starts. A third transfer of 1,000, which is allowed, takes amina from 80000 to 79000 and juma from 25000 to 26000.

*Try it with.* Move 5,000 from juma to amina after the good transfer. Work out both balances by hand first. Then add `transfer(conn, "juma", "amina", 5000)` and `print(balances(conn))` in `main` of `savings.py`, just before `conn.close()`, and run it.

### F5.5 Trade-offs: A database buys correct answers and costs a little effort

- *Store data in a database.* You gain: Exact answers to new questions, and safe changes. You pay: You must plan tables and learn SQL. Choose this when the case is: data that people will ask many questions about.
- *Store data in a spreadsheet or a file.* You gain: Nothing to set up. You pay: Two people editing at once can overwrite each other, and a crash can lose the file. Choose this when the case is: small, single-user lists.
- *Split data into many linked tables.* You gain: Each fact is written once, so it cannot disagree with itself. You pay: Queries need joins. Choose this when the case is: data with a clear owner for each fact.
- *Keep everything in one wide table.* You gain: No joins. You pay: The same fact repeats on many rows and drifts apart. Choose this when the case is: a quick report that you will throw away.
- *Use a transaction for every multi-step change.* You gain: No half-finished work. You pay: A little time to hold the change open. Choose this when the case is: any change of more than one row that must stay in step, especially money.

### F5.6 Common mistakes: Five ways to damage your data

- *Storing money as a decimal fraction.* The symptom is a total that is off by a tiny amount. The fix is to store whole numbers in minor units.
- *Making two changes with no transaction.* The symptom is money that leaves one account and never arrives. The fix is to wrap both changes in a transaction.
- *Using a name as the key.* The symptom is two members who share a name and a total that mixes them. The fix is to use a numeric `id` as the primary key and to group and search by it.
- *Joining on the wrong column.* The symptom is a result with far too many rows. The fix is to join the foreign key to the primary key and check the row count.
- *Building a query by pasting user text into it.* The symptom is a query that does what an attacker typed. The fix is to pass values as parameters, as the lab does with the `?` marker.

### F5.7 The lab: Build the group's database and roll back a failed transfer

*Goal.* Build the members and deposits database in SQLite, answer six questions in SQL and show that a failed transfer leaves both balances unchanged.

*Setup.* Python 3.11 or later, which includes SQLite. No extra packages, no internet. The code is `labs/f05_databases/savings.py`. The database lives in memory and disappears when the program ends, so the lab never changes a file.

*Steps.*

1. Run `python -m labs.f05_databases.savings`.
2. Read the six questions and the answer to each. Compare them with Table F5.1.
3. Read the first failed transfer. Find the rule that refused it.
4. Read the second failed transfer. Find the line that says it was rolled back.
5. Compare the balances before and after. Then read the balances after the good transfer.

*Results to expect.* The program prints the answers in Table F5.1, each in brackets, such as `[(5,)]` for the five members. It prints the balances before the transfers, then this:

```
Transfer (more than she has) failed: refused: CHECK constraint failed: balance_minor >= 0
Transfer (power cut after debit) failed: rolled back: power cut between the two lines
Balances after the failed transfers (unchanged):
{'amina': 80000, 'juma': 25000, 'neema': 45000, 'okello': 20000, 'zawadi': 100000}
Balances after a good transfer of 1000:
{'amina': 79000, 'juma': 26000, 'neema': 45000, 'okello': 20000, 'zawadi': 100000}
```

*When your result differs.* The answers in Table F5.1 must match exactly, because the data is fixed. If a total differs, you may have changed the data or queried the wrong table. If a rolled-back transfer changes a balance, check that both updates sit inside one transaction.

*Limits of the lab.* SQLite keeps one file and serves one writer at a time. The lab cannot show locks between many users, a server that crashes mid-write or a table of millions of rows.

*Check your work.* You have finished the lab when you can answer yes to each:

- [ ] I can write the query that counts the members.
- [ ] I can say which query uses a join and why it needs one.
- [ ] I can say why the balances did not change after the power cut.
- [ ] I can say why every amount in the lab is a whole number.

### F5.8 Exercises: Recall the words, write a query, break a transfer

*Recall*

1. What is the difference between a primary key and a foreign key?
2. What does a rollback do?
3. Why does the book store money as whole numbers in minor units, such as 1,200.00 as 120000, and never as a decimal fraction?

*Apply*

4. Write a query that returns the name of every member, in alphabetical order. Then write one that sums the deposits of week 1.

*Extend*

5. Using the fixed data, work out by hand the total of week 2 and say which member has the largest week 2 deposit.
6. Describe what the ledger would show if the power cut in the second failed transfer had struck without a transaction. Give both balances.

*Write your own*

7. Take a paper list that you know, such as farm sales or library loans. Design two tables for it, with a primary key and a foreign key. Write three rows for each table and one query that joins them. Work out its result by hand.

The answers are under Chapter F5 in the free answers book, *Systems Design by Doing: Answers to the Questions*. Each states the answer, then the common wrong answer and why it is wrong.

### F5.9 Design record: A table design for the savings group

A **data model** (template in Appendix A) decides what each table may hold and which rules the database itself will enforce. The Rule column of Table F5.2 shows its worth in the lab. The attempt to move 10,000,000 out of a balance of 80,000 was refused by the last rule, with no check written in the program.

**Table F5.2.** Tables of the savings-group database

| Table | Columns | Key | Rule |
| --- | --- | --- | --- |
| `members` | `id`, `name` | `id` is the primary key | Every name is different, because the lab's transfer finds a member by name |
| `deposits` | `id`, `member_id`, `week`, `amount_minor` | `member_id` points to `members.id` | The amount is never negative |
| `accounts` | `member_id`, `balance_minor` | `member_id` is the primary key | The balance is never below zero |

For your own data, start with the Rule column: a library might write "one copy is out to one reader at a time". A real group must change the first row, because two members can be called Amina. Drop the rule about names, and give the transfer an `id` instead.

### F5.10 Notes for practitioners: Constraints, backups and accented names in production

Skippable on a first reading.

*Production realities.* Let the database enforce the rules, with keys and checks, rather than trusting every program that touches it. In a name such as "Zoë", the letter ë takes two bytes, so the name is longer in bytes than in letters. Use a database setting that stores text as UTF-8 (Chapter F3). Real databases are not erased when a program ends, so a backup is a duty, and a restore must be tested before the day you need it. Chapter 12 and Chapter 4 go further.

*Review checklist.*

- Does every table have a primary key?
- Does every link between tables use a foreign key?
- Is every amount of money a whole number in minor units?
- Is every change of more than one row inside a transaction?
- Are query values passed as parameters, never pasted into the text?
- Has a restore from backup been tested?

*Failure stories.* The two-line ledger is a teaching case. Chapter 4 cites a published study of web applications that kept such rules in their own code, where requests arriving together could break them.

*Further reading.* Chapter 4 on transactions, Chapter 12 on databases and Chapter 22 on indexing.

### F5.11 Summary: Keep each fact once, join by key and change money inside a transaction

- A table holds rows, and each row has the same columns.
- A primary key names one row, and a foreign key points to it.
- A query asks a question, and a join pairs rows from two tables.
- A transaction makes several changes happen together or not at all.
- Store money as whole numbers in minor units.

## Chapter F6: Your computer as a workshop

*Needs: nothing from the book. You need a computer and an internet connection once, to install and to clone. You will meet: terminal, path, folder, Python interpreter, Git, repository, commit, virtual environment. Time: about 2 hours to read and set up, 30 minutes for the lab.*

![A learner stands at a tidy workbench with an open laptop on it. The laptop shows broken lines of dark red and a cross. Tools hang on a board above the bench. She reaches up to one hook that has nothing on it, only the painted outline of the missing spanner.](../figures/illustrations/out/f6.svg)

**Opening picture.** The bench is clear, but one tool is missing from its hook. A computer is the same: one missing program and the work cannot start.

### F6.1 The problem: The code works for the author and fails for you

You follow a book that has a lab. You type the command and see "command not found", or "no such file", or a wall of red text. The code is fine. Your machine is not set up the way the author's was. A workshop with no tools on the hooks and no clear bench cannot make anything.

Most of this trouble comes from four things: where you are in the folders, which version of Python you have, whether Git is installed and whether the book's tools have a clean space. This chapter sets them right, one at a time, and tests each before the next. At the end, one script answers the question that matters: is your machine ready for the labs?

### F6.2 Learning goals: Open a terminal, install the tools and run the check

By the end of this chapter you will be able to:

- Open a terminal on Windows, macOS or Linux and move between folders by path.
- Install Python and confirm the version.
- Clone the repository with Git and say what a commit is.
- Create and use a virtual environment.
- Run the check script and read its pass or fail line.

### F6.3 Core ideas: A terminal, a folder, a version history and a clean tray

Think of a workshop. The tools hang on hooks, and you reach them through the terminal. The bench is a folder. A notebook records each change, and that is Git. For each job you take a clean tray, and that is the virtual environment.

**Terminal.** A window where you type commands and read the replies, instead of clicking. It is also called the command line or the shell. On Windows, open PowerShell from the Start menu. On macOS, open Terminal from the Utilities folder. On Linux, press Ctrl, Alt and T on most desktops. Every lab in this book starts in a terminal.

**Folder.** A place on the disk that holds files and other folders.

**Path.** The written address of a file or folder, such as `C:\work\systems-design-book` on Windows or `/home/you/systems-design-book` on Linux; on a Mac the first part is `/Users` in place of `/home`. The terminal is always "in" one folder. Commands act on files in that folder unless you give a path. Table F6.1 gives the four jobs you need, written for each system.

**Table F6.1.** Commands for Windows, macOS and Linux side by side

| Job | Windows (PowerShell) | macOS and Linux |
| --- | --- | --- |
| Show where you are | `pwd` | `pwd` |
| List the files here | `dir` | `ls` |
| Move into a folder | `cd folder` | `cd folder` |
| Make a folder | `mkdir folder` | `mkdir folder` |

The paths differ a little: Windows paths use a backslash and a drive letter, and the other systems use a forward slash from a single root. PowerShell accepts `ls` as well as `dir`.

**Python interpreter.** The program that reads Python code and runs it. The labs need Python 3.11 or newer. Download it from the official Python website and, on Windows, tick the box that adds Python to the path. Here "the path" means the list of folders where the terminal looks for programs. Then open a new terminal and type `python --version`. The reply should name a version, such as `Python 3.12.1`. On macOS and Linux the command may be `python3`.

**Git.** A program that records the history of a folder of files. Check it with `git --version`.

**Repository.** A folder that Git tracks, together with its history. To get the book's code, you clone the repository, which copies the folder and its whole history to your machine.

**Commit.** One saved point in a repository's history, with a message that says what changed. A commit is a page in the notebook: you can always turn back to it.

**Virtual environment.** A private folder of tools for one project, so that its packages do not mix with those of another project. It is the clean tray. You make one with `python -m venv .venv` and switch it on, which is called activating it, so that the terminal uses its copy of Python. On Windows the activation command is `.venv\Scripts\Activate.ps1`. On macOS and Linux it is `source .venv/bin/activate`. The prompt then shows `(.venv)`.

Figure F6.1 draws where each thing sits on the disk. The project folder holds the files that you edit and run. Inside it, a folder named `.git` holds the history and a folder named `.venv` holds the tools. A push sends your commits to a copy on a server, which the figure calls the remote. A clone brings the whole repository from there to a new disk.

![One project folder on one disk. Inside it are the working files you edit and run, the repository history, in a folder named .git, and a folder named .venv that holds the tools. A commit copies work from the files into the history. The tools in .venv run the files. A copy on a server outside the disk is joined to the history by push and clone.](../figures/part0/figure_f6_1.svg)

**Figure F6.1.** Repository, working folder and virtual environment. A commit copies work into the history, and only a push sends that history to another machine. Source: section F6.3.

*Takeaway.* Set up the tools in order, keep each project in its own folder and environment, and test every step before you move on.

### F6.4 Worked example: Set out the tools in order and test each one

Set up the bench in the order of the steps, and test each step before you go on. If a step fails, stop and fix it, because the later steps rest on it.

1. *Open a terminal.* Type `pwd`. The reply is the folder that you are in.
2. *Check Python.* Type `python --version`. If it says `Python 3.11` or newer, go on. If it says an older number, or "not found", install Python and open a new terminal.
3. *Check Git.* Type `git --version`. If it is missing, install Git and open a new terminal.
4. *Clone the repository.* Type `git clone https://github.com/peterbamuhigire/systems-design-book`, then `cd systems-design-book`.
5. *Make and activate the environment.* Type `python -m venv .venv` and then the activation command for your system.
6. *Run the check script.* Type `python -m labs.f06_workshop.check --here`. It reports each step as `ok` or `FAIL` and names the first one that failed, with the fix.

The order matters. If you are in the wrong folder, the check script cannot find the book's files. If Python is too old, a correct lab can stop with a syntax error. A missing environment does no harm to a first lab, but it mixes tools between projects, so the check asks for it.

*Try it with.* Run `python --version` in a new terminal, then in the activated environment. Do the two agree? If not, which one do the labs use?

### F6.5 Trade-offs: A tidy set-up costs time now and saves it later

- *Use a virtual environment for each project.* You gain: Projects cannot break each other. You pay: One extra command and one folder. Choose this when the case is: every project.
- *Install packages system-wide.* You gain: Nothing to activate. You pay: Two projects that need different versions of one package clash. Choose this when the case is: nothing that you plan to keep.
- *Use Git for every project.* You gain: You can undo a change and see who changed what. You pay: A few commands to learn. Choose this when the case is: every project, even a solo one.
- *Copy a folder as a backup.* You gain: No new tool. You pay: Many copies with no clear order, and no record of what changed. Choose this when the case is: a one-off task only.
- *Type commands in a terminal.* You gain: The same steps on every machine and in every book. You pay: The first week feels slow. Choose this when the case is: all labs in this book.

### F6.6 Common mistakes: Six set-up faults and their fixes

- *Running a command in the wrong folder.* The symptom is "no such file" or a missing module. The fix is to run `pwd`, then `cd` to the repository folder.
- *Installing Python but not opening a new terminal.* The symptom is "command not found" straight after the install. The fix is to close the terminal and open a new one.
- *Using an old Python.* The symptom is a syntax error in code that is correct. The fix is to install 3.11 or newer and check the version.
- *Forgetting to activate the environment.* The symptom is a missing package that you installed a minute ago. The fix is to activate and look for `(.venv)` at the prompt.
- *Windows refuses to run `Activate.ps1`.* The symptom is "running scripts is disabled on this system". The fix is to type `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, answer yes and activate again. This lets your own account run scripts made on your machine.
- *Typing the command for the other system.* The symptom is "not recognised". The fix is to use the matching column of Table F6.1.

### F6.7 The lab: Check your own workshop

*Goal.* Run the check script on your own machine and read its pass or fail line.

*Setup.* A terminal in the repository folder. The code is `labs/f06_workshop/check.py`. It reads facts about your machine and changes no files.

*Steps.*

1. Run `python -m labs.f06_workshop.check`. It shows two examples, a good setup and a broken one, so the output is the same on every machine.
2. Read the broken example. Find the step where it first fails and the fix it prints.
3. Run `python -m labs.f06_workshop.check --here`. This checks your own machine.
4. If your machine prints `FAIL`, apply the fix it names, open a new terminal and run it again.

*Results to expect.* The two examples print:

```
A good setup
  ok   folder: repository files found here
  ok   python: Python 3.12.1
  ok   git: Git 2.43.0
  ok   environment: virtual environment active
PASS: workshop ready
A broken setup (old Python, no environment)
  ok   folder: repository files found here
  FAIL python: Python 3.8.0
  ok   git: Git 2.43.0
  FAIL environment: no virtual environment active
FAIL at step 'python': install Python 3.11 or newer and open a new terminal
```

Your own run prints the versions that your machine has. The script names only the first failure, so fix it and run it again to find the next.

*When your result differs.* Your versions will differ from the examples, and that is expected. A `FAIL` line is not a fault in the lab: it names the first step that is missing, with the fix. Fix that step and run the script again.

*Limits of the lab.* The check shows that the tools are present and recent enough. It cannot show that your machine is secure or backed up, or that it matches anyone else's.

*Check your work.* You have finished the lab when you can answer yes to each:

- [ ] I can say which step the broken example fails at first, and why it stops there.
- [ ] My own machine prints `PASS: workshop ready`.
- [ ] I can say what a virtual environment is for.
- [ ] I can say what a commit is.

### F6.8 Exercises: Recall the tools, fix a set-up, plan your own bench

*Recall*

1. What is the difference between a folder and a repository?
2. What does activating a virtual environment change?
3. Which command shows the version of Python?

*Apply*

4. Your terminal says `python: command not found` straight after you installed Python. Give the two most likely causes and the fix for each.

*Extend*

5. The check script lists four steps in a fixed order. Explain why "folder" comes before "environment".
6. Write the commands, in order, that take a new machine from nothing to a passing check, for your own system.

*Write your own*

7. Pick a job that you do with several tools, such as milking, baking or opening a shop. Write a set-up record for it like Table F6.2. List at least four items in the order that you check them, with the test and the fix for each.

The answers are under Chapter F6 in the free answers book, *Systems Design by Doing: Answers to the Questions*. Each states the answer, then the common wrong answer and why it is wrong.

### F6.9 Design record: A set-up record for one machine

This small **runbook** (template in Appendix A) lets you or a helper rebuild the machine after a theft or a dead disk. Its firmest line is the minimum version, 3.11, because the lab's broken example stops there with Python 3.8.0. Table F6.2 is filled in from the good example, and its last column says how to check each line again.

**Table F6.2.** Set-up record for one machine

| Item | Value | How it was checked |
| --- | --- | --- |
| Folder | The repository folder | `pwd` and the check script, step "folder" |
| Python | 3.12.1 | `python --version`, minimum 3.11 |
| Git | 2.43.0 | `git --version` |
| Environment | `.venv`, active | The `(.venv)` prompt and the check script |

For your own machine, copy the versions that `--here` prints. Then add a row for anything you rely on that the script does not look at, such as your editor, with a command or a test that proves it is there.

### F6.10 Notes for practitioners: Reproducible set-ups in production

Skippable on a first reading.

*Production realities.* Teams write the set-up down so that a new person can reach a working machine in an hour, and they test that record by following it on a clean machine. They pin the versions of Python and of each package, which means that they write the exact versions in a file, so that the same code gives the same result everywhere. A virtual environment is the first step. Containers, which you will meet in Chapter 29, go further.

*Last checked.* 19 December 2026: the check script needs Python 3.11 or newer.

*Review checklist.*

- Is the required Python version written down and checked?
- Are the package versions pinned in a file?
- Is the environment folder excluded from Git?
- Can a new machine reach a passing check by following the written steps alone?
- Is every secret kept out of the repository?

*Failure stories.* The lab's broken machine has two faults, an old Python and no environment. Mending the second one first would waste the work, because an environment made with Python 3.8 goes on using Python 3.8.

*Further reading.* Chapter F7 on reading Python, Chapter F9 on running the labs, Chapter 29 on serverless and containers and Chapter 83 on operations.

### F6.11 Summary: Set up in order and test each step

- The terminal is where you type commands, and the path says where you are.
- The labs need Python 3.11 or newer.
- Git keeps the history of a repository as commits, and each commit is a saved point you can go back to.
- A virtual environment keeps one project's tools apart from another's.
- The check script names the first step that fails and gives the fix.

## Chapter F7: Python 1: first programs

*Needs: Chapter F6, a working terminal and Python. You will meet: value, variable, type, list, dictionary, function, loop, exception, traceback. Time: about 3 hours to read and practise, 45 minutes for the lab.*

![At an open market a trader stands behind heaps of tomatoes, onions and beans and writes in a small notebook. A customer with an empty basket stands in front of the table and waits.](../figures/illustrations/out/f7.svg)

**Opening picture.** Every price is in the notebook, and every morning she works through it by hand. The customer waits while she does.

### F7.1 The problem: A trader's price list needs a program, and the first error looks like a wall

A market trader keeps a notebook of goods and prices. Each morning she looks for the cheapest good, totals a customer's basket and finds the goods that have no price yet. By hand it takes ten minutes. A short program does it in a blink, and it does the same thing every time.

A beginner's first program often does not run. Python prints a block of red text and stops. The block is not a punishment. It is a message that says what went wrong and where. A reader who can read it knows where to look. A reader who cannot read it guesses.

Which few parts of Python does the trader's program need? And when it stops with an error, which line do you read first?

### F7.2 Learning goals: Write small programs and read what Python tells you

By the end of this chapter you will be able to:

- Use values, variables, numbers and text to compute a basket total.
- Hold a set of prices in a list and in a dictionary.
- Write an `if`, a `for`, a `while` and a function.
- Read an error message and a traceback from the bottom up.
- Judge when to catch an error with `try` and `except`, and when not to.

### F7.3 Core ideas: Values, containers, choices, repeats and functions

Think of the trader's notebook. Each price is a **value**. A name on a page that points at a value is a **variable**. The list of goods is a **list**. The page that pairs each good with its price is a **dictionary**. The morning routine that she repeats is a **function**.

**Value.** One piece of data, such as the number `2500` or the text `"maize"`.

**Variable.** A name that points at a value, so that you can use the value again. In `price = 2500`, the name `price` now points at `2500`. A later line can change what it points at.

**Type.** The kind of a value, which decides what you may do with it. You can add two numbers, but you cannot add a number to a piece of text. Table F7.1 shows the basic types with an example of each.

**Table F7.1.** Python's basic types with an example of each

| Type | Name in Python | Example | Use in the trader's program |
| --- | --- | --- | --- |
| Whole number | `int` | `2500` | A price in minor units, such as shillings |
| Text | `str` | `"maize"` | The name of a good |
| Truth value | `bool` | `True` | Whether a price exists |
| List | `list` | `[2500, 4200]` | The prices in the order of the notebook |
| Dictionary | `dict` | `{"maize": 2500}` | A good paired with its price |

Money is always a whole number of minor units in this book, never a number with a decimal point. Fractions of a unit drift when a computer adds them, and a ledger that drifts cannot be trusted. Python has a second number type, `float`, for measurements such as time. Keep money out of it.

**List.** An ordered set of values in square brackets, such as `[2500, 4200, 5000]`. You reach one by its position, and positions start at zero, so `prices[0]` is `2500`. `len(prices)` gives the count, so the last position is `len(prices) - 1`.

**Dictionary.** A set of pairs, each with a key and a value, in curly brackets, such as `{"maize": 2500, "rice": 5000}`. You look up a value by its key: `prices["rice"]` is `5000`. A key with no entry is an error, so test with `"salt" in prices` first.

A program does three things with these values. It chooses, it repeats and it names a routine.

*Choosing.* An `if` runs a block only when a test is true:

```
if good in prices:
    total = total + prices[good]
```

The block is the lines indented under the `if`. Python uses the indentation to see where a block begins and ends, so keep it exact, with four spaces for each level.

**Loop.** A block that runs again and again. A `for` loop runs once for each item in a list. A `while` loop runs for as long as a test stays true. Use `for` when you know the items and `while` when you wait for a condition.

```
for good in basket:
    total = total + prices[good]
```

This `while` loop runs three times and stops when `count` reaches 3:

```
count = 0
while count < 3:
    count = count + 1
```

**Function.** A named block of code that takes inputs and gives back a result. You write it once with `def` and use it as often as you like:

```
def cheapest(prices):
    best = None
    for good, price in prices.items():
        if best is None or price < best[1]:
            best = (good, price)
    return best
```

`None` means "no value yet", and `prices.items()` gives each key with its value. `best` holds a pair, so `best[1]` is its second item, the price.

The function name says what it does. Its inputs go in the brackets, and `return` hands back the answer. A good function does one job and has no hidden inputs.

**Exception.** An object that Python raises when something goes wrong at run time, such as a `KeyError` for a missing key. It stops the program unless the code catches it.

**Traceback.** The report that Python prints when an exception stops the program: the list of calls that led to the fault, with the fault named on the last line. Read it from the bottom up. The last line says what went wrong. The line above it says which line of code did it. The lines above that show how the program got there.

You can catch an exception with `try` and `except`, so that the program goes on:

```
try:
    total = basket_total(prices, basket)
except KeyError:
    total = None
```

Catch only the fault that you expect and can handle, and name it. A bare `except` that swallows every fault hides real mistakes, and a hidden mistake in a money program becomes a wrong total that nobody sees. If you cannot say what to do about a fault, let it stop the program.

*Takeaway.* Read the last line of an error first, catch only the fault you can handle, and keep each function to one job with a stated contract.

### F7.4 Worked example: Find the cheapest good, total a basket and flag a missing price

The trader's list is `maize 2500`, `beans 4200`, `rice 5000` and `sugar 4800`, all in minor units. Each step adds one idea.

1. *A dictionary.* `prices = {"maize": 2500, "beans": 4200, "rice": 5000, "sugar": 4800}`. One name now holds four pairs.
2. *The cheapest.* A `for` loop walks the pairs and keeps the lowest. The answer is `maize`, at 2500.
3. *A basket total.* A customer buys maize, rice and maize again. A loop adds `2500 + 5000 + 2500`, which is 10000.
4. *A missing price.* A basket holds salt and tea, and the list has no price for either. A test with `in` finds them before any sum begins, so the program names the two goods instead of failing half way.
5. *A fault on purpose.* Ask for `prices["salt"]` and Python stops with a `KeyError`.

Now read a traceback. This program asks for a position one past the end of a list:

```
def last(xs):
    return xs[len(xs)]

print(last([2500, 4200, 5000]))
```

Python prints this, with the folder of your file in the quoted file name:

```
Traceback (most recent call last):
  File "broken.py", line 4, in <module>
    print(last([2500, 4200, 5000]))
  File "broken.py", line 2, in last
    return xs[len(xs)]
IndexError: list index out of range
```

Newer versions of Python also print a row of `~` and `^` marks under the exact part that failed. We leave them out here.

Read it in the order that Figure F7.1 numbers: the last line first, the failing line second and the calls above them third.

![A six-line Python traceback with a number beside each part. The last line, IndexError: list index out of range, is marked 1, what went wrong. The two lines above it, line 2 and return xs[len(xs)], are marked 2, where. The two lines above those, from line 4, are marked 3, who called it. An arrow on the right points upward: read from the bottom.](../figures/part0/figure_f7_1.svg)

**Figure F7.1.** Reading a traceback from the bottom up. Start at mark 1 for what went wrong, then climb to find where and who called it. Source: section F7.4.

Start at the bottom. `IndexError: list index out of range` says a position does not exist. The line above it, `return xs[len(xs)]`, is the line that asked. A list of three has positions 0, 1 and 2, and `len(xs)` is 3. The fix is `xs[len(xs) - 1]`, or `xs[-1]`, which means the last item. The lines above show that the call came from line 4. Often you need only the last two lines.

*Try it with.* Add `tea 3000` to the list. Which good is now the cheapest, and what is the basket total of tea twice and rice once?

### F7.5 Trade-offs: A list is simple and a dictionary is quick to search

- *A list of pairs.* You gain: Order is kept and a pair is easy to print. You pay: To find one good you must scan the whole list. Choose this when the case is: a short list, or when order matters most.
- *A dictionary.* You gain: A lookup by name, without a scan. You pay: Python keeps keys in the order you added them, but you cannot reach an item by position. Choose this when the case is: anything you look up by name.
- *`try` and `except`.* You gain: The program goes on after an expected fault. You pay: A wide `except` hides real mistakes. Choose this when the case is: one named fault that you know how to handle.
- *Testing first with `if`.* You gain: The reader sees the rule in the code. You pay: A test for each case that can fail. Choose this when the case is: a fault that is common and easy to test for.
- *A function.* You gain: One routine in one place, with a name. You pay: A little set-up. Choose this when the case is: any job that you do twice.

### F7.6 Common mistakes: Five ways a first program goes wrong

- *A missing colon or a wrong indent.* The symptom is a `SyntaxError` or an `IndentationError`. The fix is to put the colon at the end of `def`, `if`, `for` and `while` lines and to indent the block by four spaces.
- *A misspelt name.* The symptom is a `NameError`. The fix is to compare the name in the message with the name where you made the variable.
- *Joining text and a number.* The symptom is a `TypeError`. The fix is to turn the number into text with `str()` or to build the text with an f-string, which Chapter F8 shows.
- *Counting from one.* The symptom is an `IndexError` on the last item, or a missing first item. The fix is to remember that lists start at zero.
- *A wrong answer with no error.* The symptom is a program that runs and prints a wrong number. It is the hardest fault, because nothing points at it. The fix is to test the function on a case where you already know the answer.

### F7.7 The lab: Run the price programs and fix five planted errors

*Goal.* Run the trader's programs, then fix five faults, one of each kind.

*Setup.* A terminal in the repository folder. The code is in `labs/f07_python_first/`: `prices.py` holds the trader's functions and `planted.py` holds five broken programs with their fixes. Both use only the standard library.

*Steps.*

1. Run `python -m labs.f07_python_first.prices`. Read the code in `prices.py` beside the three lines it prints.
2. Run `python -m labs.f07_python_first.planted`. For each of the five kinds it prints the error that the broken program raises, then the result after the fix.
3. For each kind, open `planted.py`, read the broken program and find the fault from the message alone. Then check the fix.
4. Change a price in `PRICES` to `25.50` and run the first command again. Read the traceback from the bottom up. Then put the old price back.

*Results to expect.* The first program prints:

```
cheapest: ('maize', 2500)
basket maize, rice, maize: 10000
no price for: ['salt', 'tea']
```

The second prints, for the five kinds:

```
syntax  before: SyntaxError: expected ':' (<planted>, line 1)
        after:  6700
name    before: NameError: name 'xss' is not defined
        after:  6700
type    before: TypeError: can only concatenate str (not "int") to str
        after:  Price: 2500
index   before: IndexError: list index out of range
        after:  5000
logic   before: AssertionError: cheapest is not the smallest
        after:  2500
```

The `logic` fault raises an error only because the lab adds a check that compares the answer with the smallest price. Without that check the program would print a wrong price. In step 4, the program refuses a price that is not a whole number and says so.

*When your result differs.* Every printed line should match, because the programs use no chance. If a planted fault does not trigger, you probably fixed the wrong file or line. The folder in a traceback shows your own path, not the one in the book.

*Limits of the lab.* The five faults are small and you are told that they are there. The lab cannot teach you to find a fault that nobody has pointed out, which is the common case.

*Check your work.* You have finished the lab when you can answer yes to each:

- [ ] I can say, for each of the five kinds, which line of the message told me where to look.
- [ ] I can say why the `logic` fault gives no error unless a check is added.
- [ ] I can say why prices in the lab are whole numbers.
- [ ] I can read a traceback from the bottom up.

### F7.8 Exercises: Recall the parts, trace a program, fix a function

*Recall*

1. What is the difference between a list and a dictionary?
2. Which line of a traceback do you read first?
3. Name the five kinds of fault in the lab.

*Apply*

4. `basket_total` with a basket that holds `"salt"` stops with a `KeyError`. Write a call that catches only that fault and returns `None`.

*Extend*

5. A trader's list may have two goods at the same lowest price. Say which one `cheapest` returns and why, then change the function to return both.
6. Write `missing_count(prices, basket)`, which returns how many goods in a basket have no price. Count a repeated good each time it appears. Test it on a basket you can count by hand.

*Write your own*

7. List five things that your household buys, with prices in whole minor units. Put them in a dictionary and write a function that returns the dearest one. Work out the answer by eye first, then run the function and compare.

The answers are under Chapter F7 in the free answers book, *Systems Design by Doing: Answers to the Questions*. Each states the answer, then the common wrong answer and why it is wrong.

### F7.9 Design record: A contract for one function

This **specification** (template in Appendix A) is a contract for one function. The choice it keeps is what `basket_total` does when salt has no price. It stops with a `KeyError`, because a total that quietly left out the salt would look right. Table F7.2 gives the lab's 10000 as the example, so anyone can check the function against its contract.

**Table F7.2.** Contract for the function basket_total

| Part | Statement |
| --- | --- |
| Name and job | `basket_total(prices, basket)`: add up the price of every good in the basket |
| Inputs | `prices`, a dictionary from good to price in whole minor units; `basket`, a list of goods that may repeat |
| Output | A whole number in minor units |
| Fault: a good with no price | Raises `KeyError`; it never guesses a price |
| Fault: a price that is not a whole number | Raises `TypeError` |
| Example | Maize, rice, maize with the lab's prices gives 10000 |

Now write the contract for `cheapest`. You will have to decide two things that the lab leaves unsaid: what it returns for an empty price list, and which good wins a tie.

### F7.10 Notes for practitioners: Errors, tests and logs in production

Skippable on a first reading.

*Production realities.* In a real system, nobody sits at the terminal to read a traceback. The program writes it to a log, and a person reads it later, so a message must say what failed and with which input. Teams catch the faults that they can handle and let the rest stop the job, because a job that stops loudly is safer than one that goes on with a wrong total. They write a test for each fault that they fix, so that it cannot return unseen.

*Review checklist.*

- Does each function do one job and have a name that says which?
- Is every `except` narrow, and does it name the fault?
- Is money held in whole minor units everywhere?
- Is there a test for each fault that has been fixed?
- Does an error message name the input that caused it?

*Failure stories.* The lab's `logic` fault is the one to remember. The other four stop the program with a message. This one would name the wrong good in silence if the lab did not check it against the smallest number.

*Further reading.* Chapter F8 on the Python that the labs use, and Chapter 84 on designing tests.

### F7.11 Summary: Read the last line first and catch only what you can handle

- A variable names a value, and every value has a type.
- A list keeps order and a dictionary looks up by key.
- `if` chooses, `for` and `while` repeat, and a function names a routine.
- A traceback is read from the bottom up: the fault, then the line, then the path.
- Catch one named fault that you can handle, and let the rest stop the program.


## Chapter F8: Python 2: the Python the labs use

*Needs: Chapter F7. You will meet: comprehension, module, class, context manager, seed, hash table, queue, heap, big-O. Time: about 3 hours to read and practise, 45 minutes for the lab.*

![A young woman leans over a wooden workbench and lays the last of twelve different hand tools in a neat row. The row runs from a hammer to a spanner. An open laptop stands at the end of the bench.](../figures/illustrations/out/f8.svg)

**Opening picture.** Each tool is small and does one job. Together they look like a lot, but a learner can know all twelve in an afternoon.

### F8.1 The problem: The labs use a dozen Python habits that a first course skips

You open a lab and the code has things you have not seen: a list built in one line, a line that begins `if __name__`, a `with` block, a `random` seed, a `deque`. Each is small. Together they look like a second language, and a reader who does not know them stops reading the code and starts copying it.

You need only a short list of habits to read every lab in the book, and you can learn them in an afternoon. You also need one more idea, which is how the cost of a job grows when the job gets bigger. A program that is quick on ten items may take hours on ten million, and the choice of container decides which. So which container suits which job?

### F8.2 Learning goals: Read the lab style and choose a container

By the end of this chapter you will be able to:

- Read and write comprehensions, f-strings and modules.
- Use the main guard, a class, `with`, `lambda`, a seeded `random`, `time`, `json`, `collections` and `heapq`.
- Write a command-line recipe with `argparse`.
- Choose a list, dictionary, set, queue or heap for a job.
- Work out how long a job takes as its size grows, from its cost class, and say it in plain words.

### F8.3 Core ideas: Short forms, safe habits and the cost of a container

Think of one till at the market. Customers join a line, called a **queue**, and the order in which the till serves them is a design choice. So is the container that holds the line, and most of this chapter leads up to that choice.

First, the short forms that the labs use.

**Comprehension.** A one-line way to build a list or dictionary from another. `[p * 2 for p in prices]` builds a new list with every price doubled. `{g: p for g, p in pairs}` builds a dictionary. Use it when the loop is simple. When it needs more than a test and one expression, write a plain loop.

An *f-string* puts values into text: `f"total: {total}"`. Money is always a whole number, so you print it as it is, or format it in the chapter that needs it.

**Module.** A file of Python code that you can load with `import`. The labs use only modules from the standard library, so they need no installation. A module you write yourself is imported in the same way: `from labs.f07_python_first import prices`.

The *main guard*, `if __name__ == "__main__":`, goes at the end of a lab file. The code under it runs when you run the file, and not when another file imports it. That lets a test import a function without printing anything.

**Class.** A blueprint that bundles data and the functions that work on it. A `Till` class could hold its queue and have a method `serve()`. The labs use classes sparingly, only where the data and the routines belong together.

**Context manager.** A block, started with `with`, that sets something up and always tidies it up at the end, even after a fault. The usual example is a file: `with open("prices.json") as f:` closes the file when the block ends. Without it, a fault can leave the file open.

A `lambda` is a function with no name, written in one line, such as `lambda p: p[1]`. The labs use it for the key of a sort.

Three more modules appear again and again. `random` makes random numbers. `time` reads the clock. `json` turns a dictionary into text and back, which is how labs save a result.

**Seed.** The starting number that fixes the order of a random series. With the same seed, `random.Random(1)` gives the same numbers every time, on every machine. A lab that uses chance needs one. Without it, the reader's output cannot match the book's, and a test cannot tell a fault from bad luck. Change the seed and the run changes, so you can see how much the result depends on chance.

`argparse` reads options from the command line, such as `--seed 2`, and writes the `--help` text. Every lab with options uses it.

Now the cost of a container. Each container makes one job cheap and another dear.

**Hash table.** A structure that turns a key into a slot number with a function called a hash, and then goes straight to the slot. Python's dictionary and set are hash tables. Lookup does not scan, so it takes about the same time on ten items and on ten million. Figure F8.1 draws the idea.

![The key amina goes into a hash function, which gives a slot number, shown as 3 in this example. An arrow goes straight to slot 3 of six numbered slots, which holds the key amina and the value 120000. The other slots are never looked at.](../figures/part0/figure_f8_1.svg)

**Figure F8.1.** A dictionary as a hash table. The arrow goes straight to one slot, so the other five are never searched. Source: section F8.3.

**Queue.** A line in which the first to arrive is the first to be served. The right container takes from the front without moving every other item. Python's `collections.deque` does. A plain list does not: removing the first item makes every other item shift one place.

**Heap.** A structure whose next item out is always the smallest, and keeps that order cheaply as items come and go. Python's `heapq` module works on a list. A heap serves a priority lane: urgent customers first, and equal ones in arrival order.

**Big-O.** A short way to say how the cost of a job grows with its size, written with a capital O. If a job takes `O(n)`, doubling the input doubles the work. If it takes `O(1)`, the work stays the same. If it takes `O(n squared)`, doubling the input makes four times the work. If it takes `O(log n)`, doubling the input adds only about one step; Chapter F10 explains logarithms. The letter n is the size of the input. Big-O ignores small constant costs, so it tells you the shape of the growth and not the exact time.

The choice is set out in Table F8.1.

**Table F8.1.** Which container for which job

| Container | Cheap job | Dear job | Typical use |
| --- | --- | --- | --- |
| List | Add at the end, read by position: O(1) | Search for a value, remove from the front: O(n) | A short, ordered set of items |
| Dictionary | Look up, add or remove by key: O(1) on average | Keep sorted order | Prices by good, users by id |
| Set | Test whether an item is present: O(1) on average | Read by position | A set of ids seen so far |
| Deque | Add or remove at either end: O(1) | Read from the middle | A first-come, first-served line |
| Heap | Take the smallest: O(log n) | Search for a given item: O(n) | A priority lane |

*Takeaway.* Seed your chance, guard your imports, and pick the container by what the job does most often.

### F8.4 Worked example: One till, 25 customers and the same seed

Take one till, open for 60 minutes. Twenty-five customers arrive at random minutes. Each takes one to three minutes to serve. The lab writes this as a function with four options: a seed, a number of customers, the minutes open and the container.

1. *Fix the seed.* `random.Random(1)` draws the arrival minutes. Run it twice and you get the same minutes.
2. *Sort the arrivals.* The queue then holds customers in the order that they came.
3. *Serve.* Each minute, if the till is free and the queue is not empty, take the customer at the front and note how long they waited.
4. *Count.* At the end, the customers who arrived equal the customers served plus the customers still waiting. If that sum fails, the code is wrong. This kind of check is called conservation.
5. *Swap the container.* Run the same seed with a list and with a deque. The answers are the same. Only the cost of taking from the front differs.
6. *Add a priority lane.* A heap orders four customers: those with priority 1 first, and equal ones in arrival order.

*Try it with.* Change the seed from 1 to 2 and run twice. Do the two runs agree with each other, and do the counts still add up?

### F8.5 Trade-offs: A fast container can cost clarity or memory

- *A deque for a queue.* You gain: Taking from the front stays cheap as the line grows. You pay: Reading from the middle is slow, and the type is one more thing to import. Choose this when the case is: any first-come, first-served line.
- *A list for a queue.* You gain: Nothing to import. You pay: Each removal from the front moves every other item. Choose this when the case is: a queue that stays short, such as a dozen items.
- *A set for membership tests.* You gain: A test costs the same however large the set. You pay: No order, and each item must be hashable, which means it has a fixed value. Choose this when the case is: has this id been seen?
- *A heap for priority.* You gain: The most urgent item comes first, whenever it arrived. You pay: Only the front is ordered, not the whole line. Choose this when the case is: a priority lane or a schedule.
- *A comprehension.* You gain: A short form that reads well when it is simple. You pay: A long one is harder to read than a loop. Choose this when the case is: one test and one expression.

### F8.6 Common mistakes: Five habits that cause wrong or slow programs

- *Running random code with no seed.* The symptom is output that differs on every run, so no test can pass. The fix is to make a `random.Random(seed)` object and to print the seed.
- *Using a list as a queue for a big line.* The symptom is a program that is quick on a small test and very slow on real data. The fix is to use a `deque`.
- *Putting work at the top level of a module.* The symptom is a test that prints or runs a long job when it only imported the file. The fix is the main guard.
- *Forgetting to close a file.* The symptom is a file that is locked or half written. The fix is `with open(...)`.
- *Believing a timing from one run.* The symptom is a conclusion that a container is faster, when the machine was busy. The fix is to repeat the run and to compare the shape of the growth, as the chart in the lab does.

### F8.7 The lab: Run the till simulation and compare a list with a deque

*Goal.* Run a seeded queue simulation, confirm that no customer is lost and compare two containers.

*Setup.* A terminal in the repository folder. The code is `labs/f08_python_labs/sim.py`. It uses only the standard library and changes no files.

*Steps.*

1. Run `python -m labs.f08_python_labs.sim`. It runs the same simulation with a list and with a deque, then orders a priority lane.
2. Run it again. The numbers are the same, because the seed is the same.
3. Run `python -m labs.f08_python_labs.sim --seed 2`. The numbers change. Try `--help` to see the options. They come from `argparse` in `main`. The f-strings in `main` build the output lines.
4. Add up `served` and `waiting` and compare with `arrived`.
5. Time a much longer line with each container. Python's `timeit` module runs a line of code three times and prints the best time. Run the first command, then the second:

```
python -m timeit -n 1 -r 3 -s "from labs.f08_python_labs.sim import simulate" "simulate(1, 200000, 200000, 'list')"
python -m timeit -n 1 -r 3 -s "from labs.f08_python_labs.sim import simulate" "simulate(1, 200000, 200000, 'deque')"
```

6. Compare your two times with the shape in Figure F8.2. The axis across is the number of items in the line, and the axis up is the number of items moved, in millions. The figure counts moves because a count does not depend on your machine. The list moves more items as the line grows, and the deque moves none.

![A line chart of items moved while serving a whole line from the front. For lines of 1,000, 2,000, 4,000 and 8,000 items a list moves 499,500, 1,999,000, 7,998,000 and 31,996,000 items, a curve that bends upward. A deque moves none, a flat line on the axis. Doubling the line makes the list do about four times the work.](../figures/part0/figure_f8_2.svg)

**Figure F8.2.** Items moved when a line is served from the front, list against deque. When the line doubles, the list moves about four times as many items and the deque still moves none. Source: calculated, n(n - 1)/2 moves for a list of n items.

*Results to expect.* The default run prints:

```
list  arrived=25 served=24 waiting=1 mean wait=1.42 min
deque arrived=25 served=24 waiting=1 mean wait=1.42 min
priority lane: ['b', 'd', 'a', 'c']
```

The two containers agree. Customers are conserved: 25 arrived, 24 served and 1 waiting. In step 5 the list takes longer than the deque. The times depend on your machine, so compare your own two runs and not anyone else's numbers.

*When your result differs.* For the same seed the counts must match: 25 arrived, 24 served, 1 waiting. If they differ, check that the seed is 1.

*Limits of the lab.* It is one pretend hour at one till with simple arrivals. Real customers come in bursts and tills break, and the lab cannot show either.

*Check your work.* You have finished the lab when you can answer yes to each:

- [ ] Two runs with the same seed print the same numbers.
- [ ] A different seed prints different numbers.
- [ ] I can show that arrived equals served plus waiting.
- [ ] I can say why the deque and the list agree on the answer but not on the cost.

### F8.8 Exercises: Recall the habits, pick a container, read a cost

*Recall*

1. What does the main guard do?
2. Why does a lab need a seed?
3. Which container takes the smallest item first?

*Apply*

4. You must test whether a customer id has been seen before, for a million ids. Choose a container and say why.

*Extend*

5. A job takes 1 second for 1,000 items and runs in O(n squared). Say how long it takes for 10,000 items, and say what that means for a list used as a queue.
6. Change `service_order` so that equal priorities are served in reverse arrival order, and say why the order of ties matters to a real customer.
7. Write a list comprehension that keeps the prices above 100 from `[40, 120, 250, 90]`, and an f-string that prints how many it kept.
8. Read the `argparse` lines in `main` of `sim.py` and name the four options that they define.

*Write your own*

9. Watch a waiting line at a clinic, a mill or a bus stage, and note the longest that it gets. Write a container choice for it like Table F8.2. Then calculate how many moves a list would make to serve that line from the front.

The answers are under Chapter F8 in the free answers book, *Systems Design by Doing: Answers to the Questions*. Each states the answer, then the common wrong answer and why it is wrong.

### F8.9 Design record: A container choice for one job

The lab's list and deque both served 24 customers with the same mean wait, so the answer cannot decide between them. The cost does: to serve a line of 1,000, a list moves 499,500 items and a deque moves none. Table F8.2 is the **decision record** (template in Appendix A) that keeps this reason beside the choice.

**Table F8.2.** Container choice for the till's waiting line

| Question | Answer |
| --- | --- |
| Job | Hold waiting customers and serve the earliest first |
| Options | List, deque, heap |
| Chosen | Deque for the main line; heap for the priority lane |
| Why | Taking from the front is O(1) for a deque and O(n) for a list; a heap serves urgent customers first |
| Test | Same seed gives the same answer with a list and a deque; arrived equals served plus waiting |
| Revisit when | The line stays under a dozen customers, so a list would do, or priorities change often |

For a job of your own, fill in the first row and the last row before the others. The job tells you which operation happens most often, and that points to a row of Table F8.1. The last row should give the size at which you would choose again.

### F8.10 Notes for practitioners: Choosing containers and measuring cost in production

Skippable on a first reading.

*Production realities.* Teams rarely guess which container is faster. They measure on real data, on the machine that will run the job, and they repeat the run. Big-O tells them which choices will fail at ten times the size, and a measurement tells them whether the constant costs matter today. A simulation with a fixed seed is also how they replay a failure: the same seed gives the same run on any machine.

*Review checklist.*

- Is every random source seeded, and is the seed recorded with the result?
- Is any list used as a queue for a line that can grow?
- Is a membership test made against a list where a set would do?
- Is a conservation check in the tests, such as arrived equals served plus waiting?
- Is a cost claim backed by a repeated measurement?

*Failure stories.* A list used as a queue passes every small test. In Figure F8.2 it moves 499,500 items for a line of 1,000 and 31,996,000 for a line of 8,000: eight times the customers and 64 times the work.

*Further reading.* Chapter F9 on running the labs, Chapter F10 on the maths that the book uses and Chapter 2 on queues and load.

### F8.11 Summary: Seed your chance, guard your imports and match the container to the job

- A comprehension is a short loop; a module is a file you can import; the main guard keeps a file quiet when imported.
- A seed fixes a random series, so a result can be checked again.
- A dictionary and a set look up by hash; a deque takes from either end cheaply; a heap gives the smallest first.
- Big-O describes how cost grows with size and not the exact time.
- Choose the container by the job you do most often, then measure.

## Chapter F9: Running and reading the labs

*Needs: Chapters F6, F7 and F8. You will meet: option, reproducible, test, evidence record, NOT ASSESSED. Time: about 2 hours to read and practise, 30 minutes for the lab.*

![A young man sits at a desk behind an open laptop. He holds up a scrap of paper with one scribbled line on it and turns his head, puzzled, towards a calendar on the side wall.](../figures/illustrations/out/f9.svg)

**Opening picture.** A week later, only one scribbled line is left. It does not say what was run, what came out or which code it used.

### F9.1 The problem: You ran the lab, and nobody can tell what you ran

You run a lab. A page of numbers scrolls past, and you think it worked. A week later you want to tell a colleague what you found, or check that a change did not break anything. You cannot remember which command you typed, which numbers mattered, or which version of the code you used. Your note says "it worked".

That note is worth nothing. A claim that a check passed is only as good as the record of what was run, what came out and which code it ran on. In this book every lab ends with a result that you can compare with the book's, and every chapter asks you to keep a short record of your own.

What is the least you must write down so that someone else can check your claim? The answer is three lines, and this chapter shows how to run a lab and its tests to get them.

### F9.2 Learning goals: Run a lab, read its output and write the record

By the end of this chapter you will be able to:

- Run a lab with `python -m` and read its options with `--help`.
- Run the tests with `pytest` and tell a pass from a failure.
- Explain why a fixed seed reproduces the book's numbers, and which numbers still vary by machine.
- Read a lab's output block and tie each number to the chapter.
- Write an evidence record with the command, the result and the revision, and mark a check you did not run as NOT ASSESSED.

### F9.3 Core ideas: Command, result, revision and the record that joins them

Think of a cook who follows a recipe twice. The same ingredients and the same oven give the same cake. A different oven changes the baking time, but it does not change the recipe. A lab is the recipe, and your machine is the oven.

**Lab.** A lab in this book is a small program, with its tests, that lets you see an idea work. Each lab lives in its own folder under `labs/`, uses only the Python standard library and needs no network. You run it from the repository folder with `python -m`, followed by the folder and file name without `.py`. For example, `python -m labs.ch01_scalability.usl_lab` runs the Chapter 1 lab.

**Option.** An option is a word that you add to the command to change what the lab does, such as the seed or the number of customers in Chapter F8's lab. Every lab that has options lists them if you add `--help`. Run `--help` first. It costs a second and it tells you what you can change.

**Test.** A test is a short program that runs part of the lab and checks the answer against a number that you know to be right. The tests need one package from outside the standard library, so install it once in your virtual environment with `python -m pip install pytest`. You run the tests for Chapters F6 to F10 with `python -B -m pytest -q tests/test_part0_f06_f10.py`, or all of them with `python -B -m pytest -q`. The `-B` tells Python not to write its cache files. A pass prints a dot. A failure prints the name of the test, the line that failed and the two values that did not match. Read the last lines first, as you did with a traceback in Chapter F7.

Next, why your numbers can match the book's.

**Reproducible.** A result is reproducible when another person, running the same command on the same code, gets the same answer. A lab that uses chance becomes reproducible when it uses a fixed seed (Chapter F8). Counts, ratios and every number that comes from the seeded series should match the book exactly. What can differ is anything that depends on the machine: the time a run takes, the order of lines from tasks that run together and the number of the port that a server uses. Table F9.1 sorts them.

**Table F9.1.** What stays fixed and what varies by machine

| Kind of number | Example | Should it match the book? |
| --- | --- | --- |
| Count from a seeded run | 25 customers arrived | Yes, exactly |
| Result computed from fixed input | peak at 31.8 workers, 9086 req/s | Yes, exactly |
| Time a run takes | The two times in step 5 of section F8.7 | No; it depends on your machine |
| Port or process number | port 8000 | No; it can differ |
| Result with a different seed | mean wait 2.08 minutes (seed 2) | No; a new seed gives a new series |

When a number should match and does not, you have found something worth a note. When it need not match and does not, you have found nothing.

Now the record.

**Evidence record.** An evidence record states what you ran, what you saw and on which version of the code. It has three parts, and Figure F9.1 shows where each comes from. The second record in the figure is for a check that nobody ran, which this section explains below.

![On the left, three things stand in a column: the command you typed, the result it printed and the revision of the code. An arrow leads from each to its line in one evidence record on the right. Below stands a second record, for a check that was not run. It has the same three lines, and its result reads NOT ASSESSED (check not run).](../figures/part0/figure_f9_1.svg)

**Figure F9.1.** Where the three parts of an evidence record come from. The second record keeps the same three lines, so a check that was not run is stated and not hidden. Source: section F9.3.

1. The *command*: the exact text that you typed, so that anyone can type it again.
2. The *result*: the line or lines that came out, or the number that you read from them.
3. The *revision*: the short code that names the saved version of the code, which `git rev-parse --short HEAD` prints (Chapter F6).

If you did not run a check, you do not leave it out and you do not guess. You write NOT ASSESSED in the result.

**NOT ASSESSED.** These words, written in the result of a record, tell the reader that the check exists, that it was not run and that nothing is claimed about it. A record that says NOT ASSESSED is honest. A record that says "passed" for a check nobody ran is a lie, even if the code is fine.

*Takeaway.* Write the command, the result and the revision of every run, and write NOT ASSESSED for any check you did not run.

### F9.4 Worked example: Run Chapter 1's lab and write its record

Take the Chapter 1 lab, which fits a scaling curve and prints the number of workers at which adding more stops helping.

1. *Read the options.* Run `python -m labs.ch01_scalability.usl_lab --help`. You see `--fit-points` and `--db-instances`.
2. *Run it with no options.* Many lines print. The one that matters is `peak at 31.8 workers, 9086 req/s`.
3. *Compare with the book.* Table F9.1 says a result computed from fixed input should match exactly. It does.
4. *Read the revision.* Run `git rev-parse --short HEAD`. Suppose it prints `abc1234`.
5. *Write the record.*

```
Command: python -B -m labs.ch01_scalability.usl_lab
Result: peak at 31.8 workers, 9086 req/s
Revision: abc1234
```

6. *Record the check you did not run.* You did not run the tests, so write a second record with `Result: NOT ASSESSED (check not run)`. You do not say that they passed.

Notice what the record leaves out. It does not say "it worked", and it does not copy the whole screen. It holds the least that lets another person repeat the run and compare.

*Try it with.* Write the record for step 6 yourself, for a check that you did not run. What do you put under `Result`?

### F9.5 Trade-offs: A fuller record costs minutes and saves arguments

- *A three-line record.* You gain: It takes a minute and anyone can read it. You pay: It leaves out the machine and the options. Choose this when the case is: a lab you run once to learn.
- *A record with the machine and the options.* You gain: Someone with different numbers can see why. You pay: More to write, and more that can go out of date. Choose this when the case is: a result that others will rely on.
- *A saved log of the whole run.* You gain: Nothing is missing. You pay: Long to read, and it may hold paths or names that you do not want to share. Choose this when the case is: a check that failed and that you need to examine.
- *A fixed seed.* You gain: Your numbers match the book's. You pay: One seed shows one run, so it can hide a result that depends on chance. Choose this when the case is: learning and testing; then try a second seed to see the spread.

### F9.6 Common mistakes: Five ways a record goes wrong

- *Writing "it worked".* The symptom is a note that no one can check. The fix is the three parts.
- *Leaving out the revision.* The symptom is a result that no one can tie to a version, so a later change cannot be ruled in or out. The fix is to run `git rev-parse --short HEAD` and paste it.
- *Writing a pass for a check you did not run.* The symptom is a trust that breaks the first time the check is run. The fix is NOT ASSESSED.
- *Comparing a timing with the book.* The symptom is worry about a number that is allowed to differ. The fix is Table F9.1.
- *Running the lab from the wrong folder.* The symptom is `No module named labs`. The fix is to change to the repository folder first (Chapter F6).

### F9.7 The lab: Run Chapter 1's lab and write the record

*Goal.* Run a lab and its tests end to end, then write an evidence record from what you see.

*Setup.* A terminal in the repository folder. The code is `labs/f09_running_labs/record.py`. It uses only the standard library and changes no files.

*Steps.*

1. Run `python -m labs.ch01_scalability.usl_lab --help` and read the options.
2. Run `python -B -m labs.ch01_scalability.usl_lab` and find the line that starts `peak at`.
3. Run `git rev-parse --short HEAD` and note the revision.
4. Run `python -B -m labs.f09_running_labs.record`. It builds three records and reports the parts that each one lacks.
5. Write your own record for step 2 in a file or a note, then use `check_record` in `record.py` on it, or read the three examples and compare.
6. Run `python -B -m pytest -q tests/test_part0_f06_f10.py` and write a record for it, with the number of tests that passed.

*Results to expect.* Step 2 prints the line `peak at 31.8 workers, 9086 req/s`. Step 4 prints:

```
[complete]
Command: python -B -m labs.ch01_scalability.usl_lab
Result: peak at 31.8 workers, 9086 req/s
Revision: abc1234
missing: nothing
[unrun check]
Command: python -B -m pytest -q
Result: NOT ASSESSED (check not run)
Revision: abc1234
missing: nothing
[incomplete]
Result: it worked
missing: ['command', 'revision']
```

The revision in your own record will differ from `abc1234`, because it names your copy of the code.

*When your result differs.* A result computed from fixed input must match exactly. The revision and any timing will differ, because they belong to your copy and your machine. If the peak line differs, compare your revision with the book's before you blame the lab. If the tests fail, record the failure; do not edit the record to say they passed.

*Limits of the lab.* A record proves what happened on your copy at one moment. It cannot prove that the lab works on another machine or next year.

*Check your work.* You have finished the lab when you can answer yes to each:

- [ ] My record has a command, a result and a revision.
- [ ] A check that I did not run says NOT ASSESSED.
- [ ] I can say which numbers in a lab's output should match the book and which may not.
- [ ] I read `--help` before I changed an option.

### F9.8 Exercises: Recall the parts, read an output, mend a record

*Recall*

1. What are the three parts of an evidence record?
2. What does a fixed seed make reproducible, and what can it not fix?
3. What do you write for a check that you did not run?

*Apply*

4. A reader reports that their run of the Chapter 1 lab printed `peak at 31.8 workers, 9086 req/s` but the run took 4 seconds and the book's author's run took 2. Is anything wrong? Say why.

*Extend*

5. Your colleague sends this record: "Tests passed. Revision abc1234." List what is missing and write the record again, with the command and the result as you would expect them.
6. Change `check_record` so that a result of `NOT ASSESSED` with no reason counts as incomplete, and say why a reason helps the reader.
7. Say which command shows the options of the Chapter 1 lab, and how you run that lab with `python -m`.

*Write your own*

8. Measure something by hand, such as the water in a tank, a day's eggs or the cash in a till. Write an evidence record for it, with the date and time in place of the revision. Add a second record for a check that you did not make.

The answers are under Chapter F9 in the free answers book, *Systems Design by Doing: Answers to the Questions*. Each states the answer, then the common wrong answer and why it is wrong.

### F9.9 Design record: An evidence record for one run

This **evidence record** (template in Appendix A) lets a reader decide how far to rely on the Chapter 1 result. The peak of 31.8 workers can be relied on, because anyone can run the command and compare. Nothing is claimed for the tests, and Table F9.2 says so in its own row.

**Table F9.2.** Evidence record for the Chapter 1 lab run

| Part | Entry |
| --- | --- |
| Command | `python -B -m labs.ch01_scalability.usl_lab` |
| Result | peak at 31.8 workers, 9086 req/s |
| Revision | The short code printed by `git rev-parse --short HEAD` |
| Not run | The tests: NOT ASSESSED |
| Matches the book | Yes; the result is computed from fixed input |

When you write one for another lab, look first at the last row. If the lab uses chance, record the seed there. If the result is a time, write that it depends on the machine, and name the machine.

### F9.10 Notes for practitioners: Evidence in production

Skippable on a first reading.

*Production realities.* Teams keep the same three parts, with more detail. A test report names the command, the build number and the version of the code, and a release is signed off against it. A check that did not run is listed as not run, because a gap that is written down can be closed, and a gap that is hidden turns up in production. Records are kept with the code, so that the revision they name still exists.

*Last checked.* 19 December 2026: naming the command, result and revision does not depend on any tool version.

*Review checklist.*

- Does every claim of a pass point to a command, a result and a revision?
- Is every check that was skipped marked NOT ASSESSED, with a reason?
- Are timings kept out of the comparison with expected values?
- Is the seed recorded with every result that uses chance?
- Does the record hold only repository paths, with no names or machine paths?

*Failure stories.* The third record in the lab says only `it worked`. As a teaching case, picture a release approved on that note. When it fails, nobody can say which version was tested, or whether any test ran.

*Further reading.* Chapter F10 on the maths that the book uses and Chapter 84 on designing tests.

### F9.11 Summary: Command, result, revision, and say what you did not run

- A lab is a small program with tests; run it with `python -m` and read `--help` first.
- A fixed seed makes counts and computed results reproducible; timings and ports vary by machine.
- An evidence record holds the command, the result and the revision.
- A check that you did not run is marked NOT ASSESSED and never left out or guessed.

## Chapter F10: The maths in this book

*Needs: Chapters F3, F7, F8 and F9. You will meet: average, median, percentile, power, logarithm, probability, independent events, rate, Little's Law, estimate. Time: about 4 hours to read and practise, 45 minutes for the lab.*

![A service hall with a row of windows along the back wall. Nineteen people walk away to the door on the right. In front, in a row of empty chairs, one tired woman in an orange dress still sits under the wall clock, holding a small paper slip.](../figures/illustrations/out/f10.svg)

**Opening picture.** Nineteen people were served quickly and one was not. The average speaks for the nineteen, so it hides the one still in the chair.

### F10.1 The problem: The average says the service is fine, and the users say it is not

A service answers 100 requests. Most take 80 to 100 milliseconds. Five take far longer: three take 800 and two take 2,000. The average is 146 milliseconds, and the dashboard shows it in green. Yet one user in twenty waited close to a second or more, and the two unluckiest waited two seconds.

Nothing in that dashboard is false. It is the wrong number for the question. The book's later chapters use a small set of ideas from school maths again and again: averages and percentiles, powers and logarithms, the chance of several things going right, rates, and rough estimates. You do not need more than that, and you need to feel at home with it.

Which numbers would have shown the trouble? And before a service is built, how do you work out roughly how much it can do?

### F10.2 Learning goals: Describe data fairly and estimate before you build

By the end of this chapter you will be able to:

- Work with percentages, averages, the median and percentiles by hand and in Python.
- Use powers and logarithms and say what a logarithm counts.
- Find the chance that independent events all happen.
- State Little's Law in words and use it once.
- Read a formula and its Greek letters, and read a chart without being fooled.
- Make a back-of-the-envelope estimate and check it by simulation.

### F10.3 Core ideas: Spread, powers, chance, flow and honest charts

Think of a queue at a clinic. The average wait looks fine, while the last patient waits all afternoon. The average describes the queue and hides the patient.

**Average.** The average, or mean, is the sum of the values divided by how many there are. For the 100 response times, it is 14,600 divided by 100, which is 146 milliseconds. A few very large values pull it up, and a few very small ones pull it down, so it can describe a number that almost no request had.

**Median.** The median is the middle value when the values are put in order. For 100 values it sits between the 50th and the 51st. Here both are 80 milliseconds, so the median is 80. A few slow requests do not move it. It tells you what a typical request feels like.

**Percentile.** A percentile says how a value ranks. The 99th percentile, or p99, is the smallest value that 99 of every 100 values do not exceed. We use the nearest-rank method: sort the values, work out the rank as the percentage times the count, round up, and read the value at that place. For p99 of 100 values the rank is 99, and the 99th value is 2,000 milliseconds. The p50 is the median. The slow end of the sorted list is called the tail, and the average hides it. In Figure F10.1 each bar is one request, from the fastest on the left to the slowest on the right. The height of a bar is its response time in milliseconds.

![A bar chart of 100 response times sorted from fastest to slowest: 50 at 80 milliseconds, 30 at 90, 15 at 100, 3 at 800 and 2 at 2,000. A line marks the mean at 146 milliseconds, just above the 95 short bars. A marker shows the 99th percentile at 2,000 milliseconds, among the last two bars.](../figures/part0/figure_f10_1.svg)

**Figure F10.1.** Mean and p99 of 100 response times. The mean of 146 ms describes no request at all, while the p99 of 2,000 ms shows what the slowest callers met. Source: section F10.3.

**Power.** A power says how many times to multiply a number by itself: two to the power 10, written 2^10, is 1,024. Memory sizes and the number of nodes in a tree grow like this.

**Logarithm.** The reverse question gives the logarithm: it counts how many times you multiply, or halve. The logarithm base 2 of 1,024 is 10, because you halve 1,024 ten times to reach 1. Searching a sorted list of a million items by halving takes about 20 steps, because 2^20 is just over a million. That is why O(log n) in Chapter F8 is so cheap.

**Probability.** Probability is a number from 0 to 1 that says how likely something is: 0.9 means nine times in ten.

**Independent events.** When two things do not affect each other they are independent events, and the chance that both happen is the product of their chances. If a call to each of two services succeeds 90 times in 100, the chance that both succeed is 0.9 times 0.9, which is 0.81. Five steps that each succeed 99 times in 100 succeed together about 95 times in 100. The more parts a request touches, the worse its chance.

**Rate.** A rate is an amount per unit of time, such as 50 requests per second.

**Little's Law.** Rates join up through Little's Law (Chapter 2), which says that the average number of requests in a system equals the arrival rate times the average time each stays. At 50 requests per second, with each request taking 0.2 seconds, there are 10 requests in the system on average. You will use it to size queues and pools.

**Estimate.** An estimate is a rough answer that you work out quickly, to the right size of number, before you build or measure. Eight workers that each take 40 milliseconds per request can do 25 requests per second each, so 200 in all. The estimate is not exact, because real times vary. So you check it by simulation, which is a program that mimics the system with chance in it and a fixed seed. If the two agree, uneven times have not upset the sum. If they do not, look for what the sum left out. The lab's simulation always has the next request ready, so it does not test a rush of arrivals.

A **cost sheet** is an estimate in money: count what the month brings (requests, gigabytes stored, gigabytes sent out), multiply each by its price, and add the lines. Take a rural video service whose 2,000 viewers each watch 30 videos of 50 MB. It sends out 3,000 GB. At an assumed $0.08 per GB, that one line is $240 of a $248.48 bill (Table D.3, `labs/f10_maths/cost_sheet.py`). Check the model as well as the sums: data sent out, also called egress, follows what is watched and not what is stored.

You must also read formulas and charts without being fooled. A formula is a sentence in symbols. Greek letters are names for numbers: sigma, the contention in Chapter 1, and lambda, an arrival rate. Table F10.1 lists the symbols this book uses most.

**Table F10.1.** Reading a formula: symbols and what they mean

| Symbol | Name | In plain words | Example |
| --- | --- | --- | --- |
| n | n | Count or size of the input | 1,000 items |
| p | p | A probability or a percentile | p = 0.9, or p99 |
| lambda (λ) | lambda | Arrival rate | 50 requests per second |
| W | W | Average time in the system | 0.2 seconds |
| L | L | Average number in the system | 10 requests |
| sigma (σ) | sigma | Share of work that waits in line | 0.05 |
| log2 | log base 2 | How many halvings | log2 of 1,024 is 10 |

Two traps catch careful readers. The first is the truncated axis. Two bars of 102 and 98 are 1.04 times apart, but a chart whose axis starts at 97.5 draws them 9 times apart. Figure F10.2 draws the two values twice. The height of each bar is its value, a plain number with no unit. The axis on the left starts at 97.5 and the axis on the right starts at 0.

![Two bar charts of the same values, 102 and 98. On the left the axis starts at 97.5, so the bar for 98 looks nine times shorter than the bar for 102. On the right the axis starts at zero and the two bars look almost equal, 1.04 times apart.](../figures/part0/figure_f10_2.svg)

**Figure F10.2.** A truncated axis against the full axis. Read where each axis starts before you compare the heights of the bars. Source: section F10.3.

The second is Simpson's paradox: a result can hold in every group and reverse when the groups are added together. Treatment A heals 93 in 100 in the first group against 87 for B, and 73 against 69 in the second. A wins both. Yet added together, A heals 78 in 100 and B heals 83. The groups are not the same size. Of A's 350 patients, 263 were in the second group, where fewer people heal, and of B's 350 only 80 were. That mix pulls A's total down. In Figure F10.3 the height of each bar is the number of patients healed in every 100, for each group and for the two together.

![A chart of the share healed per 100 under treatments A and B. In group 1, A heals 93 and B 87. In group 2, A heals 73 and B 69. Added together, A heals 78 and B 83, so B is ahead in the total although A is ahead in each group. The counts under the bars give the cause: 263 of A's 350 patients were in group 2, where fewer people heal, and 270 of B's 350 were in group 1.](../figures/part0/figure_f10_3.svg)

**Figure F10.3.** Simpson's paradox: two groups and the combined total. The counts under the bars explain the reversal: most patients given A were in the group that heals less often. Source: section F10.3.

The cure for both traps is the same: ask what the numbers are counted from, and look at the full scale.

*Takeaway.* Report the tail and not only the average, check what a number is counted from, and estimate before you build.

### F10.4 Worked example: The slow tail, the capacity and the formula

Take the 100 response times from the lab: 50 at 80 ms, 30 at 90, 15 at 100, 3 at 800 and 2 at 2,000.

1. *Find the mean.* The sum is 4,000 plus 2,700 plus 1,500 plus 2,400 plus 4,000, which is 14,600. Divided by 100 it is 146 ms.
2. *Find the median.* Sort the values. The first 50 are all 80, so the 50th is 80. With nearest rank, p50 is the 50th value, 80 ms.
3. *Find p99.* The rank is 99. The 96th to 98th values are 800 and the 99th and 100th are 2,000. So p99 is 2,000 ms.
4. *Say what it means.* The mean is 146 ms and looks healthy, but one request in 20 takes 800 ms or more, and p99 is 25 times the median.
5. *Estimate the capacity.* Eight workers, 40 ms each: 8 times 1,000 divided by 40 is 200 requests per second.
6. *Check by simulation.* The lab sends 4,000 requests, with service times that vary by 20% either way, to the first free worker. It finds about 200. The estimate was close.
7. *Use Little's Law once.* Take a second, slower service, where each request needs 0.2 seconds of work. At 50 requests per second, 10 requests are in progress on average. If each worker holds one at a time, 10 workers would never rest, so you need more than 10.

Step 7 can save a design. A pool of 8 workers at 0.2 seconds each finishes only 40 requests per second while 50 arrive, so the line grows without end. You know that before you build it.

*Try it with.* Change the eight workers to ten, keep 40 ms each, and estimate the capacity. Then say what the mean would hide if two more requests took 2,000 ms.

### F10.5 Trade-offs: A simple number is easy to read and easy to misuse

- *The average.* You gain: Easy to compute and to explain. You pay: A few extremes hide or distort it. Choose this when the case is: data with no long tail, or totals such as cost per day.
- *The median.* You gain: A typical value that outliers cannot move. You pay: It says nothing about the worst cases. Choose this when the case is: what a typical user sees.
- *A high percentile.* You gain: It shows the slow tail that users feel. You pay: It needs many values to be steady, and it is noisier than the median. Choose this when the case is: promises about response time.
- *A quick estimate.* You gain: An answer in minutes, before any code. You pay: It ignores variation and waiting. Choose this when the case is: ruling designs in or out.
- *A simulation.* You gain: It includes chance, and waiting too if you model the arrivals. You pay: It takes code and care, and it is only as good as its model. Choose this when the case is: checking an estimate that matters.

### F10.6 Common mistakes: Five ways the numbers fool you

- *Reporting only the average.* The symptom is a green dashboard and unhappy users. The fix is to report p50 and p99 together.
- *Averaging percentiles.* The symptom is a number that matches no group of requests. The fix is to merge the raw values, or the counts in each bucket, and take the percentile of the merged data.
- *Multiplying chances that are not independent.* The symptom is an estimate far too good, such as a pair of services that fail together because they share one database. The fix is to ask whether one failure makes another more likely.
- *Trusting a chart with a cut axis.* The symptom is a large change in the picture and a small one in the numbers. The fix is to read the axis labels and start bars at zero.
- *Skipping the check on an estimate.* The symptom is a design built on a number never tested. The fix is a short simulation with a seed.

### F10.7 The lab: Compute percentiles by hand and by code, then estimate and simulate

*Goal.* Work out p50 and p99 by hand and in Python, estimate a service's capacity, then check the estimate by simulation.

*Setup.* A terminal in the repository folder. The code is `labs/f10_maths/stats.py`. It uses only the standard library, uses a fixed seed and changes no files.

*Steps.*

1. By hand, work out the mean, p50 and p99 of the 100 response times in section F10.4, before you run anything.
2. Run `python -m labs.f10_maths.stats`.
3. Compare each number with yours. If one differs, find out why before you go on.
4. Look at `percentile` in `stats.py`. Check that it matches the nearest-rank rule from section F10.3.
5. Type `python` to start Python and enter `from labs.f10_maths.stats import simulate_capacity, estimate_capacity`. Then enter `simulate_capacity(4, 40)` and `estimate_capacity(4, 40)`, for 4 workers and 40 ms. They should agree again, near 100. Type `exit()` to leave Python.
6. Run `python -B -m pytest -q tests/test_part0_f06_f10.py` and write an evidence record for it (Chapter F9).
7. In Python, enter `import math` and then `math.log10(1000)`, and say what this logarithm counts. It prints 3.0 because 1,000 is 10 x 10 x 10, which is three tens multiplied together.
8. Find the chance that three independent events, each with a chance of 0.95, all happen: `0.95 * 0.95 * 0.95`. It is about 0.857.
9. Read the two charts in Figure F10.2. Start with the axis: write down where each one begins. Then find the `truncated axis` line in the output and say which of its two numbers each chart shows.

*Results to expect.* The run prints:

```
mean 146.0 ms   p50 80 ms   p99 2000 ms
Little's Law: 50 req/s x 0.2 s = 10.0 in the system
estimate: 200 req/s; simulated: 200 req/s
truncated axis: {'true_ratio': 1.04, 'visual_ratio': 9.0}
Simpson:
{'a_better_in_every_group': True, 'a_better_overall': False, 'overall_a': 0.78, 'overall_b': 0.826}
```

Figure F10.4 has two parts. In the upper part each row is one worker, and the distance across is one second. In the lower part the length of each bar is the number of requests finished per second, first estimated and then simulated.

![Eight rows, one for each worker, over one second. Each row is filled with 25 requests of 40 milliseconds, one after another. Eight rows of 25 make 200 requests in a second. Below, two bars of equal length show the estimate, 200 requests per second, and the simulated capacity, 200.](../figures/part0/figure_f10_4.svg)

**Figure F10.4.** Estimated and simulated capacity of an eight-worker service. Each worker fits 25 requests of 40 ms into one second, so eight workers finish 200. Source: section F10.7.

*When your result differs.* The mean, p50 and p99 must match exactly, because the values are fixed. The simulated capacity should sit within the 5% tolerance of the estimate. If it does not, check that you used eight workers and 40 ms.

*Limits of the lab.* The response times are made up, and in the simulation the next request is always ready. Real traffic comes in bursts and real workers share a database, so the estimate is a first check and not a forecast.

*Check your work.* You have finished the lab when you can answer yes to each:

- [ ] My hand figures for the mean, p50 and p99 match the output.
- [ ] I can say why the p99 is 25 times the median.
- [ ] My estimate and the simulation agree within 5%.
- [ ] I can explain why the truncated axis shows 9 times and not 1.04.

### F10.8 Exercises: Recall the terms, work a percentile, check an estimate

*Recall*

1. Why can the average mislead for response times?
2. What does a logarithm count?
3. State Little's Law in words.

*Apply*

4. A request calls three services that each succeed 95 times in 100, independently. What is the chance that all three succeed?
5. A service gets 120 requests per second and each takes 0.5 seconds. How many requests are in the system on average?

*Extend*

6. Take the values 10, 10, 10, 10, 500. Find the mean, the median and the 80th percentile, and say which describes the typical value best.
7. A report says "average p99 across ten servers is 300 ms". Say what is wrong with that figure and what to ask for.
8. Read the formula L = lambda x W with Table F10.1. Say what L, lambda and W stand for. Then say what a chart whose axis starts at 97.5 does to two bars of 102 and 98, so that you are not fooled by it.

*Write your own*

9. Time ten waits of your own, for water, a bus or a web page. Find the mean, the median and the 90th percentile by nearest rank. Say which number you would give to someone who is planning their day, and why.

*Repair an estimate*

10. A dairy cooperative wants a photo of the scale at every milk delivery, so that arguments about litres can be settled. It has 6,000 farmers, and each delivers twice a day. A photo is 300 KB. Every photo is kept for 90 days on two disks, so that one broken disk loses nothing. A quarter of the day's photos arrive in the busiest hour. All these figures are assumptions. Link speeds are given in kilobits per second (kb/s), and a *kilobit* is 1,000 bits. A colleague sends you this estimate:

```
Photos a day:     6,000 x 2 = 12,000
Storage a day:    12,000 x 300 KB = 3.6 GB
Storage needed:   3.6 GB x 30 days = 108 GB, so buy one 128 GB disk
Photos a second:  12,000 / 86,400 = 0.14
Link needed:      0.14 x 300 = 42 kb/s, so a 64 kb/s link will do
```

The first two lines are right. The other three hold four faults. Find each one, say how many times too small it makes the answer, and write the estimate again.

The answers are under Chapter F10 in the free answers book, *Systems Design by Doing: Answers to the Questions*. Each states the answer, then the common wrong answer and why it is wrong.

### F10.9 Design record: A capacity estimate for one service

An **estimate record** (template in Appendix A) shows whether eight workers are enough for the load you expect. The sum gives 200 requests per second, and the simulation, with times that vary by 20% either way, gives 200 too. Table F10.2 also names what neither of them tested.

**Table F10.2.** Capacity estimate for one service

| Question | Answer |
| --- | --- |
| Question asked | How many requests per second can eight workers serve? |
| Inputs | 8 workers; 40 ms per request |
| Arithmetic | 8 times 1,000 divided by 40 is 200 |
| Estimate | 200 requests per second |
| Check | Seeded simulation of 4,000 requests gives 200 |
| Tolerance | Within 5% |
| Not covered | Waiting under bursts; slow requests |

For a service of your own, measure the time per request, because every other line depends on it. Then write the busiest load you expect beside the estimate. If the two are close, the row "Not covered" is where the trouble will start.

### F10.10 Notes for practitioners: Percentiles and estimates in production

Skippable on a first reading.

*Production realities.* Teams set promises as percentiles, such as "99% of requests in under 300 ms", because a mean cannot say that. Monitoring systems keep counts in buckets so that percentiles can be merged across servers, and they never average the percentiles themselves. Capacity is first estimated on paper, then tested under load, and the estimate is kept so that the difference between the two can be studied.

*Review checklist.*

- Are p50 and p99 reported together, with the number of values behind them?
- Are percentiles merged from raw counts and never averaged?
- Is each product of probabilities based on events that are really independent?
- Is every estimate checked by a simulation or a measurement?
- Do charts of bars start at zero, and are the axes labelled?

*Failure stories.* The green dashboard is a teaching case, but the Simpson's paradox figures are real. They compare two treatments for kidney stones, with small stones as group 1 and large stones as group 2. Source: C. R. Charig and others, "Comparison of treatment of renal calculi by open surgery, percutaneous nephrolithotomy, and extracorporeal shockwave lithotripsy", *British Medical Journal*, 1986; counts checked in December 2026 against the table in a later review.

*Further reading.* Chapter 2 on latency, throughput and Little's Law, Chapter F8 on how cost grows and Chapter 84 on designing tests.

### F10.11 Summary: Report the tail, multiply chances with care and check every estimate

- The average hides a slow tail; the median shows the typical value, and p99 is the time that 99 requests in 100 do not exceed.
- A logarithm counts the halvings, so halving a million items down to one takes about 20 steps.
- The chance that independent events all happen is the product of their chances.
- Little's Law links the number in a system to the arrival rate and the time each stays.
- A quick estimate is worth having, and a seeded simulation checks it; read the axis of every chart and ask what a total is counted from.

#### Part 0 closer: Looking back

This part gave you the words, the tools and the sums. One system, a payment sent by phone, touched most of them: the phones, the network, a server and a database.

*Mixed exercise.* A payment leaves the sender's phone but the receiver sees it ten minutes late. (a) List the parts of the system on the path (F1). (b) Say which of those parts a slow database (F5) would delay. (c) Say how you would check your answer with a lab (F9).

*Answer.* (a) The sender's phone, the network, the application server, the database and the receiver's phone. (b) The step where the server saves or reads the record, so the delay shows between the server and the receiver, not on the sender's phone. (c) Time each step on its own, as the labs in Chapters F3 and F8 do, and run each timing more than once. Record the command, the result and the revision. If the answer to (b) is right, the save or the read takes most of the ten minutes.

*Next.* Part 1 uses these words to measure how systems behave under load and failure.
