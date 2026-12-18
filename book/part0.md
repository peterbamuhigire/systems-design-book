# Part 0: Foundations

This part is for readers who are new to computers, to programming or to how software is built. It teaches the few ideas that every later chapter takes for granted: what a system is, how systems get built, how a computer does its work, how the internet carries messages, how a database keeps data, how to set up your tools, how to read and run Python, how to run the labs and which sums you need.

If you already work as a developer, you may skip Part 0 and start at Chapter 1. Come back to a chapter when a word or a sum in a later chapter is new to you. Each chapter here has the same shape as every other chapter in the book, so you will not need to learn a second way of reading.

Read the chapters in order. Each one ends in a lab that you run, and each lab prints the numbers that the chapter quotes. Run the lab before you go on. You learn more from one number that you produced than from ten that you read.

## Chapter F1: What a system is

*Needs: nothing. You will meet: system, boundary, component, input, output, flow, interface, feedback loop, failure. Time: about 1 hour to read, 30 minutes for the lab.*

### F1.1 The problem: A payment that leaves the sender's phone can still fail somewhere she cannot see

Amina sends 5,000 shillings from her phone to a shop till. She taps "Send" and waits. Nothing happens for ten seconds. Then she sees an error. Did the money leave her account? She does not know. The shop owner does not know either. Both of them phone the support desk.

Behind that one tap sit several parts that pass the request along: the app, the network, the mobile-money service, the ledger that keeps the balances, and the service that sends the receipt. If any one of them stops, Amina sees something different. Two of those failures leave her money safe. One of them takes her money and hides the proof.

This chapter answers one question. What is a system, and how do you find the place where it can break?

### F1.2 Learning goals: Name the parts of a system and predict what a failure looks like

By the end of this chapter you will be able to:

- name the parts, the boundary, the inputs, the outputs and the flows of a system described in a story;
- trace one mobile-money transfer from the sender's phone to the ledger and list every hand-off;
- explain a feedback loop and give one example that steadies a system and one that runs away;
- predict what the sender sees when one named part fails.

### F1.3 Core ideas: A system is parts, a boundary and the flows between them

**System.** A set of parts that work together to do something that no part does alone. A market stall chain is a system. A grower picks tomatoes, a carrier brings them to town, a stall holder sells them and a buyer takes them home. Remove the carrier and the buyer gets no tomatoes, though every other part is fine.

**Component.** One part of a system that you can name and point at. In the stall chain the carrier is a component. In Amina's payment the ledger is a component.

**Boundary.** The line that separates the system from everything else. Inside the line are the parts you design and are answerable for. Outside the line is the environment: the people, the other systems and the weather you do not control. You draw the boundary yourself, and you can draw it in more than one place. Draw it around the mobile-money company and Amina's phone is outside. Draw it around the whole payment and her phone is inside. Decide where it goes before you start, because everything outside the line is something you must expect and cannot command.

**Input and output.** An input is something that crosses the boundary into the system. An output is something that crosses it going out. For the mobile-money service, an input is "send 5,000 shillings from this phone to that till". An output is "payment done" or "payment refused". Figure F1.2 draws one system with its boundary, its inputs and its outputs. In words: a box in the middle holds the components, a dashed line around it is the boundary, arrows entering the line are inputs and arrows leaving it are outputs.

**Flow.** The movement of something between two components: a message, a sum of money or a file. Every arrow in a diagram of a system is a flow. Each arrow also needs a name for what it carries and a direction.

**Interface.** The agreed way for one component to ask another for something. The ledger's interface might say: "give me two account numbers and an amount in whole shillings, and I will tell you whether the money moved". A component that follows its interface can be replaced by another one that follows the same interface, and the parts around it do not notice.

*Diagram: the five parts of a transfer in order, with an arrow for each hand-off (flow diagram · shows the chain Figure F1.1 draws)*

**Feedback loop.** A chain in which the output of a system comes back to change its input. There are two kinds, and the difference matters. A loop that shrinks a gap steadies the system. A loop that widens a gap makes it run away. Figure F1.3 shows both with the same shape of drawing. In words:

- A room thermostat steadies. The room gets too hot, the thermostat switches the heater off, the room cools and the thermostat switches it on again. The gap between the room and the target stays small.
- A queue at a payment service can run away. The service slows down, so users press "Send" again, so the service gets more requests, so it slows down further. Each turn of the loop makes the next one worse.

**Failure.** The moment a component stops doing what its interface promises. A failure is not the same as a mistake: a disk that wears out and a network cable that someone cuts are failures that nobody made on purpose. Designers expect failures. The skill is to know in advance what each failure looks like from the outside.

### F1.4 Worked example: Five parts, five arrows and what each failure hides

Amina's 5,000-shilling transfer runs through five parts in a fixed order. Figure F1.1 draws the chain: app, network, mobile-money service, ledger, notification. Read it left to right. Each arrow is a hand-off from one part to the next.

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
2. *Network off.* The request times out. Nothing reached the provider. No money moved.
3. *Service off.* The provider answers "service unavailable". No money moved.
4. *Ledger off.* The service has checked the PIN and the limit but cannot move the money. The payment is refused. No money moved.
5. *Notification off.* The ledger moved 5,000 shillings. The receipt never arrived. Amina sees "paid, but no receipt".

The result to remember is the last row. A failure before the ledger moves nothing. A failure after the ledger moves the money and hides the proof. This is why a designer makes the receipt a separate step that can be tried again, and why Amina should check her balance before she sends the money a second time.

### F1.5 Trade-offs: Where you draw the boundary decides what you can promise

Drawing the boundary tightly gives you less to design and more to depend on. Drawing it widely gives you more control and more to build.

- *Tight boundary (the service only).* You gain: A small system you can test fully. You pay: You rely on phones and networks you do not run. Choose it for: A team that owns one service.
- *Wide boundary (phone to ledger).* You gain: One owner for the whole experience. You pay: More parts, more failures, more people. Choose it for: A product team that is answerable for the customer.
- *One large component.* You gain: Few hand-offs, few arrows to fail. You pay: One failure takes everything down. Choose it for: A first version of a small system.
- *Many small components.* You gain: Each can fail and be fixed alone. You pay: Every arrow is a new place to fail. Choose it for: A system that must keep running while parts change.

### F1.6 Common mistakes: Four ways to misread a system

- *Drawing boxes and no arrows.* The symptom is a diagram that lists parts but cannot tell you what happens when one stops. The fix is to draw every flow and name what it carries.
- *Forgetting the environment.* The symptom is a design that works on a test network and fails in a village with weak signal. The fix is to list every input that crosses the boundary and ask who controls it.
- *Treating an arrow as instant and safe.* The symptom is code that never handles a timeout. The fix is to list connect, send, wait and confirm for each arrow, as in Table F1.1.
- *Counting a repeat as new.* The symptom is a second payment after the first one succeeded, because the sender saw an error. The fix is to design a failure after the ledger so that the sender can learn the true state.

### F1.7 The lab: Trace a transfer and switch off one part

*Goal.* Run a toy transfer, then switch off each part in turn and read what Amina sees.

*Setup.* Python 3.11 or later, no extra packages. The code is `labs/f01_system/transfer.py`. Money is a whole number of minor units, so 5,000 shillings is the integer 5000.

*Steps.*

1. Open a terminal in the folder that holds the repository.
2. Run `python -m labs.f01_system.transfer`.
3. Read the first trace. Every part says `ok` and the ledger changes by 5000.
4. Read the five traces that follow. In each, one part says `FAILED` and the later parts do not run.
5. For each failed part, write down what Amina sees and whether money moved. Check your answers against the table below.
6. Run the command a second time. The output is the same, because the lab has no randomness.

*Results to expect.* With every part working, the outcome is `ok` and the ledger change is 5000. With one part switched off, the lab prints:

```
app                    app_will_not_open                 ledger change 0
network                request_timed_out                 ledger change 0
mobile_money_service   service_unavailable               ledger change 0
ledger                 payment_refused_no_money_moved    ledger change 0
notification           paid_but_no_receipt               ledger change 5000
```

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

The answers are in `labs/f01_system/ANSWERS.md` and in the answer key's notes. Each states the answer, then the common wrong answer and why it is wrong.

### F1.9 Design record: A failure-mode table for the transfer

The artefact is a **failure-mode table** (template in Appendix A). Table F1.2 comes straight from the lab result in F1.7.

**Table F1.2.** Failure-mode table for the five-part transfer

| Part | What the sender sees | Money moved? | What the design must do |
| --- | --- | --- | --- |
| App | App will not open | No | Nothing; the sender tries again later |
| Network | Request timed out | No | Tell the sender to check the balance first |
| Mobile-money service | Service unavailable | No | Show a clear message and retry later |
| Ledger | Payment refused | No | Refuse cleanly; keep no half-finished record |
| Notification | Paid, no receipt | Yes | Retry the receipt; show the transfer in history |

Now do the same for your own system.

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

*Failure stories.* No sourced failure story is cited here yet. The chapter's story, Amina's payment, is a teaching case and not a report of a real event. Later chapters cite real incidents with sources and dates (Chapters 9 and 11).

*Further reading.* Chapter 9 on messages between components, Chapter 11 on failure, and the glossary at the back of the book for the terms in this chapter.

### F1.11 Summary: Draw the boundary, name every flow, expect every failure

- A system is parts, a boundary and the flows between them.
- Draw the boundary yourself and list what crosses it.
- Every arrow hides a chain of steps, and each step can fail.
- A feedback loop steadies a system when it shrinks a gap and runs away when it widens one.
- A failure after the money moves is worse than one before, because it hides the proof.

Further reading: Chapter 11 on fault tolerance and the second half of Chapter 9 on retries.

## Chapter F2: How systems get built

*Needs: Chapter F1 (a system has parts, a boundary and failures). You will meet: lifecycle, stakeholder, requirement, testable requirement, quality attribute, target, decision record, essential complexity, accidental complexity. Time: about 1.5 hours to read, 45 minutes for the lab.*

### F2.1 The problem: A client who says "make it nice" cannot say when the work is done

A school asks a small team to build a way for parents to pay fees by phone. The bursar writes five wishes on a sheet. Payment should be quick. It must not lose anybody's money. Parents should get proof. It should work on the last day of term. The school should see an up-to-date list.

The team builds for six weeks. On the last day of term, 600 parents try to pay in one hour. The page is slow, a few payments are missing from the list and the bursar says it is not what she asked for. The team says it is quick. She says it is not. Nobody can settle the argument, because "quick" never had a number.

This chapter answers one question. How do you turn a wish into something that a test can pass or fail?

### F2.2 Learning goals: Turn wishes into tests and record the choices

By the end of this chapter you will be able to:

- describe the stages of the lifecycle and the gate at the end of each;
- name the stakeholders of a system and say what each needs;
- rewrite a vague wish as a requirement that a test can pass or fail;
- state a quality as a number with a target and a way to measure it;
- write a decision record with options, a choice and a reason;
- say how a designer reads this book and how to check code before trusting it.

### F2.3 Core ideas: Stages, people, tests and recorded choices

**Lifecycle.** The series of stages that a piece of software passes through from idea to retirement. Figure F2.1 draws a simple one: understand the need, specify it, design, build, test, release, operate. In words: seven boxes in a row, and under each one the deliverable that the stage must produce. Each stage ends at a gate. The gate asks whether the deliverable is good enough, and it either accepts the work or sends it back. A requirements list is the deliverable of the second stage. A tested build is the deliverable of the fifth.

*Diagram: seven lifecycle stages, each ending in a gate that accepts the deliverable or sends it back (flow diagram · shows what must exist before the next stage starts)*

**Stakeholder.** Anybody who is affected by the system or who can affect it. The user is one stakeholder. There are others, and Table F2.1 lists the five you will meet most often.

**Table F2.1.** Stakeholders and what each needs

| Stakeholder | Who they are in the school-fees system | What they need |
| --- | --- | --- |
| Payer | The parent who pays | A fast payment and a receipt |
| User | The bursar who reads the list | A list that is right and recent |
| Operator | The person who keeps it running | Clear alarms and a way to restart |
| Maintainer | The developer who changes it later | Code and records they can read |
| Regulator | The body that sets rules for money and data | Records that show who paid, and when |

**Requirement.** A statement of what the system must do or be.

**Testable requirement.** A requirement that a test can pass or fail. It needs two things: a verb that says what happens, and a number that says how much, how fast or how many. "Payment should be quick" has neither. "A parent completes a fee payment in under 30 seconds at the 95th percentile" has both.

**Quality attribute.** A property of the system as a whole, such as speed, safety, availability or ease of change. To make a quality testable, give it a target and a measure.

**Target.** A number that says how good is good enough, plus a measure that says how you will check it. Speed becomes "95 parents in 100 finish in under 30 seconds". The measure is the 95th percentile of the time from tap to confirmation, and the target is 30 seconds. A percentile is the value that a stated share of readings fall under; F10 explains it fully.

**Decision record.** A short note that says what you chose, what else you considered and why. It lists at least two real options and one more: do nothing. It names what would make you change your mind. A year later, when someone asks why the system takes mobile money and not cards, the record answers in one minute.

Designers also separate two kinds of difficulty.

**Essential complexity.** Difficulty that belongs to the problem itself: parents pay different amounts at different times, and the rules cannot be made simpler.

**Accidental complexity.** Difficulty that comes from the way we chose to build: a tool that needs ten steps where two would do.

Remove accidental complexity. Respect the essential kind.

Last, a word on how to read this book and any code. Read the code before you trust it. Run it, change one number and check that the output changes in the way you predicted. This rule applies to code that you write, code in this book and code produced by a tool that writes code for you. Make it run, make it right, then make it fast, and check each step.

### F2.4 Worked example: Five wishes become five requirements and one decision

The five wishes become five requirements. Table F2.2 gives each one a verb, a number, a measure and a target.

**Table F2.2.** Five wishes and their testable requirements

| Wish | Requirement | Measure | Target |
| --- | --- | --- | --- |
| Payment should be quick | R1: A parent completes a fee payment in under 30 seconds at the 95th percentile | 95th percentile of time from tap to confirmation | 30 seconds |
| Must not lose money | R2: The ledger records every confirmed payment | Confirmed payments minus recorded payments | 0 lost in 10,000 test payments |
| Parents get proof | R3: A parent receives an SMS receipt within 60 seconds | Share of receipts sent within 60 seconds | 99 in 100 |
| Works on the last day | R4: The system survives 500 payments in one minute | Payments per minute with no errors | 500 |
| Always up to date | R5: The school sees each new payment in its list within 5 minutes | Delay from payment to list | 5 minutes |

Check the first row. The wish "quick" has no number, so the check finds "no number" and "no verb". R1 has "completes" as its verb and "30 seconds" as its number, so it passes.

Now the decision: which payment channels to accept. The options are mobile money only, mobile money and cards, and do nothing. Mobile money is cheap and most parents have a phone. Cards reach more parents but add fees and security work. Doing nothing leaves the cash queues and the lost receipts. The team chooses mobile money only, because it meets R1 to R5 at the lowest cost. It will revisit the choice after one term, if more than 10 parents in 100 cannot pay. These numbers are assumptions for the example.

### F2.5 Trade-offs: Precise requirements cost effort and save arguments

- *Write testable requirements first.* You gain: An end to arguments about "done". You pay: Hours of talking with the client. Choose it for: Any work that someone will pay for.
- *Start building and clarify later.* You gain: Early progress you can show. You pay: Rework when the client sees it. Choose it for: A small experiment you will throw away.
- *Strict gates at each stage.* You gain: Faults found early, when they are cheap to fix. You pay: Slower stages. Choose it for: Money, health or safety systems.
- *Light gates.* You gain: Fast delivery. You pay: Faults found late. Choose it for: Prototypes and internal tools.

### F2.6 Common mistakes: Five ways a brief goes wrong

- *Writing a quality with no number.* The symptom is a team and a client who each think they are right. The fix is to give every quality a measure and a target.
- *Asking only the user.* The symptom is a system that the operator cannot keep running. The fix is to list all five stakeholders in Table F2.1 and ask each one.
- *Skipping the decision record.* The symptom is a new developer who undoes a choice without knowing why it was made. The fix is to write four lines: the options, the choice, the reason and the revisit rule.
- *Listing only the options you like.* The symptom is a record that shows one real option. The fix is to include "do nothing" every time.
- *Trusting code because it runs.* The symptom is a payment function that works on the happy path and loses money on a timeout. The fix is to read it and test the failure cases first.

### F2.7 The lab: Turn five wishes into five tests and one record

*Goal.* Run a checker that rejects a vague wish and accepts a testable requirement, then read a decision record that the checker also checks.

*Setup.* Python 3.11 or later, no extra packages. The code is `labs/f02_lifecycle/requirements.py`.

*Steps.*

1. Run `python -m labs.f02_lifecycle.requirements`.
2. For each of the five wishes, read the requirement it became and its measure and target.
3. Find the line that says a vague wish is rejected. Read the two problems it reports.
4. Read the decision record: its options, its choice, its reason and its revisit rule.
5. Write your own sixth requirement about a school-fees quality that is not on the list, with a verb and a number, and compare it with the checker's rule.

*Results to expect.* All five requirements print `ok`. The vague wish "Make it nice" is rejected with two problems, `no number` and `no verb`. The decision record lists three options (mobile money only, mobile money and cards, do nothing), names mobile money only as the choice and reports no problems.

*Check your work.* You have finished the lab when you can answer yes to each:

- [ ] Each requirement I wrote has a verb and a number.
- [ ] I can say why "quick" was rejected.
- [ ] My decision record lists "do nothing".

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

The answers are in `labs/f02_lifecycle/ANSWERS.md`. Each states the answer, then the common wrong answer and why it is wrong.

### F2.9 Design record: A requirements table and a decision record

The artefact is a **requirements table** and a **decision record** (templates in Appendix A). Table F2.3 shows the decision record from the lab.

**Table F2.3.** Decision record for the school-fees payment channels

| Item | Entry |
| --- | --- |
| Decision | Which payment channels to accept |
| Context | Parents use mobile money, cards and cash at the bursar's office |
| Options | Mobile money only; mobile money and cards; do nothing |
| Chosen | Mobile money only |
| Why | It meets R1 to R5 at the lowest cost; cards wait until a term of data exists |
| Revisit | After one term, if more than 10 parents in 100 cannot pay |

Now do the same for your own system.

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

*Failure stories.* No sourced failure story is cited here yet. The school-fees case is a teaching example. Chapter 77 on requirements and Chapter 78 on decisions cite real cases with sources and dates.

*Further reading.* Chapter 77 on writing requirements and Chapter 78 on decision records. Appendix A holds the templates used in this chapter.

### F2.11 Summary: Give every wish a number and every choice a record

- A lifecycle is a series of stages, and each stage ends in a gate.
- Name the stakeholders: the payer, the user, the operator, the maintainer and the regulator.
- A testable requirement has a verb and a number.
- A quality is a number with a target and a way to measure it.
- Write down what you chose, what else you considered and what would change your mind.

Further reading: Chapters 77 and 78 for the full method, and the review checklist in F2.10.

## Chapter F3: How a computer does work

*Needs: Chapter F1 (a system has parts, flows and failures); Chapter F2 (a quality is a number with a target). You will meet: processor, core, memory, disk, cache, bit, byte, hexadecimal, latency, UTF-8, thread, race condition, lock. Time: about 2 hours to read, 1 hour for the lab.*

### F3.1 The problem: A computer is fast at some things and very slow at others

Two cashiers share one till drawer. The shop counts 200 sales in a morning, 100 for each cashier. At closing, the drawer holds the takings for only 100 sales. Neither cashier made an arithmetic mistake. Each one looked at the total on the drawer's display, added a sale and wrote the new total back, and some of the time both looked before either wrote.

The same thing happens inside a computer. Two parts of one program can read the same number, change it and write it back at the same moment, so one change erases the other. And before that happens, a different problem is already there: reading a number from memory takes about a hundred nanoseconds, reading it from a disk takes a thousand times longer, and reading it over a network takes longer still.

This chapter answers two questions. What does each part of a computer cost in time? And how do two workers sharing one number lose an update?

### F3.2 Learning goals: Name the parts, count in bytes, order the costs and show a race

By the end of this chapter you will be able to:

- name the parts of a computer and say what each is for;
- convert between bits, bytes, binary and hexadecimal, and between byte units;
- order memory, disk and network by access time and give each a rough number;
- show a race between two threads and fix it with a lock;
- name the other concurrency failures in one line each.

### F3.3 Core ideas: Each part of a computer sits at a different distance and a different cost

**Processor.** The part of a computer that carries out instructions. Modern processors hold several cores.

**Core.** One unit inside the processor that can follow one stream of instructions at a time. A processor with four cores can do four things at once.

**Memory.** Holds the data that the processor is working on now. It is fast, it is small and it forgets everything when the power goes off.

**Disk.** Holds data for the long term. It keeps its contents without power, it is large and it is slow.

**Cache.** A small, fast store that keeps a copy of data that was used lately, so the next request for it is quick. A computer has caches at several levels, and so do the systems in later chapters.

Think of a desk. The notepad on the desk is the cache. The drawer is memory. The filing room down the corridor is the disk. The post that goes to another town is the network. Figure F3.1 draws the same picture with the processor at the centre and the other parts at growing distances.

**Latency.** The time one request takes from the moment it is sent to the moment its answer arrives. For the parts of a computer, it is the time to read or write one item. Table F3.1 gives round figures for each part and scales them to human time. The scale is one nanosecond of machine time as one second of human time. The figures are round numbers for teaching, from the lab, and they vary by machine.

**Table F3.1.** Access times scaled to human time

| Part | Time in nanoseconds | Scaled: 1 ns is 1 s | What it is like |
| --- | --- | --- | --- |
| Memory | 100 | 100 seconds | Opening a drawer |
| Disk | 100,000 | About 1.2 days | Walking to the filing room and back |
| Network | 500,000 | About 5.8 days | Waiting for the post |

Memory is a thousand times faster than disk in this table, and disk is five times faster than the network. Notice the jumps. They are why every later chapter on caching, replication and speed spends so much effort on keeping data close.

*Diagram: processor at the centre with memory, disk and network at growing distances (layout diagram · shows which part is nearest to the processor)*

**Bit and byte.** A bit is one binary digit, a 0 or a 1. A byte is eight bits. A byte can hold 256 different values, from 0 to 255.

**UTF-8.** The common way to turn text into bytes, because text is stored as numbers. A plain English letter takes one byte. A letter with an accent, such as the é in "café", takes two. A symbol from another script may take three or four. That is why a name with accents is longer in bytes than it looks.

**Hexadecimal.** A way to write numbers in base 16, with the digits 0 to 9 and the letters a to f. One hexadecimal digit stands for four bits, so two digits stand for one byte. The number 255 is `ff` in hexadecimal and `11111111` in binary. Programmers use it because it is short and lines up with bytes.

Units of bytes come in two families. A kilobyte (KB) is 1,000 bytes. A kibibyte (KiB) is 1,024 bytes. A megabyte (MB) is 1,000,000 bytes and a mebibyte (MiB) is 1,048,576. A gigabyte (GB) is 1,000,000,000 bytes. Disk makers use the first family, and many operating systems show the second. When a number matters, check which one is meant.

**Thread.** One stream of work inside a running program. A program with two threads does two things at the same time, or seems to. Threads share the program's memory, and that is where the trouble starts.

**Race condition.** A fault in which the result depends on which thread runs first. In the till story, two cashiers read the same total, each adds one sale and writes it back. The first write is erased by the second. This is a lost update, and it gives no error. Figure F3.3 shows the interleaving in words: thread A reads 0, thread B reads 0, A writes 1, B writes 1, and the counter reads 1 after two additions.

**Lock.** A device that lets one thread at a time work on a shared number. A lock fixes the race. Thread A takes the lock, reads, writes and releases it. Thread B waits for the lock and then does the same. The count ends at 2.

Locks bring their own failures. In a deadlock, two threads each hold one lock and wait for the other's, and neither moves. In a livelock, threads keep changing state to be polite and make no progress. In starvation, one thread never gets its turn because others always go first. All three, and the lost update, appear again in Chapter 4.

### F3.4 Worked example: Two threads add 100 each and the lock saves 100 updates

Two threads each add 1 to a shared counter 100 times. The right total is 200.

Take the unsafe version first. In each round both threads read the counter before either writes. So both read the same value and both write that value plus 1. Two additions add only 1 to the total. After 100 rounds the counter reads 100. The other 100 updates are lost.

Now the safe version. Each thread takes the lock, reads the counter, adds 1, writes it back and releases the lock. The additions happen one at a time. After 200 additions the counter reads 200.

The lab forces the bad interleaving with a barrier, so the unsafe run gives 100 every time and not only sometimes. A real race is much less tidy: it fails on some runs and not on others, which is why it is so hard to find.

### F3.5 Trade-offs: Speed and safety pull in opposite directions

- *Keep data in memory.* You gain: Reads in about 100 ns. You pay: Loses data at power cut; costs more per byte. Choose it for: Data you can rebuild, such as a cache.
- *Keep data on disk.* You gain: Survives power loss; cheap. You pay: About 1,000 times slower than memory. Choose it for: Records you cannot lose.
- *Read over the network.* You gain: Reaches data on other machines. You pay: Longest wait; can fail. Choose it for: Data that must be shared.
- *One thread, no lock.* You gain: No lost updates; simple. You pay: One core does all the work. Choose it for: Small programs.
- *Many threads with a lock.* You gain: Uses all cores. You pay: Waiting, deadlock risk. Choose it for: Programs with heavy work that can be split.

### F3.6 Common mistakes: Five ways to misjudge a computer

- *Treating memory, disk and network as equally fast.* The symptom is a program that reads from a file inside a loop and runs a thousand times slower than expected. The fix is to read once, keep the data in memory and compare the times in Table F3.1.
- *Mixing KB and KiB.* The symptom is a "1 GB" file that does not fit in "1 GiB" of space, or the reverse. The fix is to state which unit you mean.
- *Measuring once.* The symptom is a timing that changes every run. The fix is to repeat the measurement and report the median.
- *Sharing a number between threads with no lock.* The symptom is a total that is sometimes too small and never gives an error. The fix is to guard every shared write with a lock.
- *Counting characters as bytes.* The symptom is a name with an accent that is cut in the middle of a letter. The fix is to count bytes in UTF-8 and cut only at character boundaries.

### F3.7 The lab: Time the parts of your machine and make two threads race

*Goal.* Print the scaled access times, time memory, disk and a network round trip on your own machine, and then make two threads race on one counter and fix it with a lock.

*Setup.* Python 3.11 or later, no extra packages, no internet. The costs code is `labs/f03_computer/costs.py` and the race code is `labs/f03_computer/races.py`. The network test uses a loopback connection, which stays inside your machine.

*Steps.*

1. Run `python -m labs.f03_computer.costs`. Read the scaled table.
2. Run `python -m labs.f03_computer.costs --measure`. Read the median time of each part on your machine.
3. Divide the disk time by the memory time. Write the answer down. Figure F3.2 plots these three times on a log scale.
4. Run `python -m labs.f03_computer.races`. Read the total without a lock and with a lock.
5. Run the race again. The unsafe total is the same, because the lab forces the bad order.

*Results to expect.* The scaled table prints memory 100 s, disk 100,000 s (about 1.16 days) and network 500,000 s (about 5.79 days). Measured times depend on your machine, so no fixed number is promised. Memory is at least ten times faster than disk and than the loopback network on any ordinary machine. A loopback trip never crosses a wire, so it can beat a disk write; a real wire is slower. The race prints:

```
Expected total: 200
Without a lock: 100 (updates were lost)
With a lock:    200
```

*Check your work.* You have finished the lab when you can answer yes to each:

- [ ] I can say which of memory, disk and network was fastest on my machine and by how many times.
- [ ] I can explain why the loopback time is not a real network time.
- [ ] I can say why the unsafe total is 100 and not 200.
- [ ] My locked total is 200.

### F3.8 Exercises: Recall the costs, convert the units, change the race

*Recall*

1. What does a cache do, in one sentence?
2. How many values can one byte hold?
3. What is the difference between a deadlock and a livelock?

*Apply*

4. Write 200 in binary and in hexadecimal. Then say how many bytes the word "café" takes in UTF-8.

*Extend*

5. Change the race so that three threads add 100 each. Predict the unsafe total before you run it, then the locked total.
6. A program reads 1,000 records from disk one at a time and then does the same from memory. Using Table F3.1, estimate how many times longer the disk version takes.

The answers are in `labs/f03_computer/ANSWERS.md`. Each states the answer, then the common wrong answer and why it is wrong.

### F3.9 Design record: A cost table for one machine

The artefact is a **capacity estimate** (template in Appendix A), here in its smallest form: a cost table. Table F3.2 uses the nominal figures and the lab's race result.

**Table F3.2.** Cost table and race result for one machine

| Item | Value | Basis |
| --- | --- | --- |
| Memory access | 100 ns | assumption (round figure for teaching) |
| Disk access | 100,000 ns | assumption (round figure for teaching) |
| Network access | 500,000 ns | assumption (round figure for teaching) |
| Disk against memory | 1,000 times | 100,000 / 100 |
| Counter without a lock | 100 of 200 | from the lab, forced interleaving |
| Counter with a lock | 200 of 200 | from the lab |

Now do the same for your own system.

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

*Failure stories.* No sourced failure story is cited here yet. The two-cashier story is a teaching case. Chapter 4 and Chapter 81 cite real concurrency faults with sources and dates.

*Further reading.* Chapter 4 on transactions, Chapter 14 on caching and Chapter 81 on money. Appendix D will list the numbers every designer carries.

### F3.11 Summary: Keep data close and guard what threads share

- A computer is fast at memory and slow at disk and network, by orders of magnitude.
- A bit is 0 or 1, a byte is eight bits and hexadecimal writes a byte in two digits.
- Check whether KB or KiB is meant.
- Two threads that share a number can lose an update without any error.
- A lock makes the updates happen one at a time.

Further reading: Chapter 4 on transactions and Chapter 14 on caching.

## Chapter F4: How the internet carries a request

*Needs: Chapter F1 (a system has parts and flows); Chapter F3 (latency and bytes). You will meet: client, server, IP address, port, DNS, TCP, TLS, HTTP, method, header, status code, JSON. Time: about 2 hours to read, 1 hour for the lab.*

### F4.1 The problem: A parent taps "check balance" and the page does not load

A parent opens the school's app to see a child's fee balance. The screen spins for ten seconds and then says "Something went wrong". The parent cannot tell what failed. The phone may have no signal. The school's name may not have been found. The school's computer may be down, or it may be turning away callers because too many are asking at once.

Each of those causes needs a different reaction. A parent with no signal should move to a better spot. A school with a crashed computer should be told. An app that is being turned away should wait and ask again. To react well, you must know the steps that one request goes through and what each step can say back.

This chapter answers two questions. What happens between a tap and a page? And what do the short codes at the top of a reply mean?

### F4.2 Learning goals: Follow a request, read an address and read the reply

By the end of this chapter you will be able to:

- follow one web request from a browser to a server and back, naming each step;
- read an IP address, a port and a URL;
- say what DNS, TCP and TLS each add, in one sentence each;
- read a raw HTTP request and reply and name the method, the headers, the status code and the body;
- explain why 404, 429 and 503 differ and what a client should do on each.

### F4.3 Core ideas: A request is a short text message that crosses four steps first

**Client and server.** A client is a program that asks for something. A server is a program that waits for asks and answers them. A browser is a client. The school's computer is a server. One machine can be both, as you will see when the lab runs both on your own computer.

Think of the post. You write a letter and the post office carries it to a street address. The building has many flats, so the letter also carries a flat number. If you only know the name of the person, you look the address up in a directory. For a letter that matters, you pay for a registered letter, so that both ends know it arrived, and you seal it in an envelope so that no one in between can read it. Each part of that story has a counterpart on the internet.

**IP address.** The number that names one machine on a network, as a street address names one building. An address such as `192.168.1.20` is four numbers from 0 to 255. The address `127.0.0.1` is special. It always means "this machine", and traffic sent to it never leaves the machine. The lab uses it so that nothing goes out over the internet.

**Port.** A number that picks one program on a machine, as a flat number picks one home in a building. A web server usually listens on port 80 for plain requests and port 443 for secure ones. A web address can name a port after a colon, as in `127.0.0.1:8000`.

**DNS.** The Domain Name System, which turns a name such as `school.example` into an IP address. It is the directory. Your browser asks it first, because people remember names and machines need numbers.

**TCP.** The Transmission Control Protocol, which opens a connection between two machines and makes sure that every byte arrives, in order, or tells you that it did not. It is the registered letter. Opening a connection costs one round trip, which is the time for a message to go across and come back.

**TLS.** Transport Layer Security, which scrambles the bytes on the wire so that only the two ends can read them, and proves that the server is the one the address says. It is the sealed envelope. It costs one or two more round trips for its handshake.

Put the four steps in order. The browser asks DNS for the address. It opens a TCP connection to that address and port. It runs the TLS handshake. Only then does it send the request. Figure F4.1 draws this path. Each step takes time, which is why a first visit to a site is slower than the second.

*Diagram: browser, name lookup, connection, handshake, request and reply in order (sequence diagram · shows what happens before the first byte of the page is sent)*

**HTTP.** The HyperText Transfer Protocol, the set of rules for the request and the reply that cross the connection. Both are plain text with a fixed shape. A request has a start line, some header lines, a blank line and sometimes a body. A reply has a status line, header lines, a blank line and a body.

**Method.** The first word of a request, which says what the client wants done. `GET` means read this. `POST` means create or send this. `PUT` replaces something and `DELETE` removes it. A `GET` must not change anything on the server, so it is safe to repeat.

**Header.** One line of extra information, written as a name, a colon and a value. `Accept: application/json` tells the server what kind of body the client can read. `Content-Length: 45` says how many bytes the body holds. `Retry-After: 30` tells the client to wait thirty seconds.

**Status code.** A three-digit number at the top of a reply that says what happened. The first digit gives the family. A 2 means success. A 3 means look somewhere else. A 4 means the request was wrong, so repeating it unchanged will not help. A 5 means the server failed, so trying again later may help. Table F4.1 lists the codes that this chapter uses.

**Table F4.1.** Common HTTP status codes and what a client does

| Code | Name | Meaning | What a client does |
| --- | --- | --- | --- |
| 200 | OK | The request worked | Read the body |
| 404 | Not Found | Nothing lives at this address | Stop and fix the address |
| 429 | Too Many Requests | You are asking too often | Wait as long as `Retry-After` says, then retry |
| 503 | Service Unavailable | The server cannot answer now | Retry later, with longer waits each time |

**JSON.** JavaScript Object Notation, a text format for data. It writes a set of named values inside curly braces, as in `{"student": "amina", "balance_minor": 120000}`. Almost every web service sends its data this way, because people and programs can both read it. The name `balance_minor` follows the book's rule that money is a whole number in minor units, so 120000 is 1,200.00 in the major unit.

### F4.4 Worked example: One fee-balance request, line by line

The school keeps a fee balance for each student. The app asks for the balance of a student named amina. Figure F4.2 labels the exchange. Read it in order.

The browser has the address `http://school.example/balance/amina`. It asks DNS for the IP address of `school.example`. It opens a connection to that address. On a real site the address would begin `https://` and the TLS handshake would come next. The request is then sent:

```
GET /balance/amina HTTP/1.1
Host: school.example
Accept: application/json
```

The first line is the start line. `GET` is the method. `/balance/amina` is the path, which names the thing wanted. `HTTP/1.1` is the version of the rules. The two lines after it are headers. The blank line that ends them tells the server that the request is over.

The server finds amina and answers:

```
HTTP/1.1 200 OK
Content-Type: application/json
Content-Length: 45

{"balance_minor": 120000, "student": "amina"}
```

The first line is the status line, with the status code 200. The headers say that the body is JSON and is 45 bytes long. After the blank line comes the body. The app reads `balance_minor`, divides by 100 and shows 1,200.00.

Now ask for a student who does not exist. The server answers `404 Not Found`. The request was well formed, but nothing lives at that address. Asking again will give the same answer, so the client must stop and fix the address. Ask too often and the server answers `429 Too Many Requests` with `Retry-After: 30`, so wait thirty seconds. If the server is down for repair, it answers `503 Service Unavailable` with `Retry-After: 60`. Waiting helps in both cases. Only the 404 is a mistake that waiting cannot cure.

### F4.5 Trade-offs: Every extra step buys safety and costs time

- *Use a name (DNS).* You gain: People can remember the address, and the owner can move the server. You pay: One extra lookup before the first request. Choose it for: Every public service.
- *Use a secure connection (TLS).* You gain: No one in between can read or change the bytes. You pay: One or two extra round trips on a new connection. Choose it for: Anything with a login, a name or money in it, which is nearly everything.
- *Open a new connection for each request.* You gain: Simple code. You pay: The connection and handshake cost repeat every time. Choose it for: Rare requests.
- *Keep a connection open and reuse it.* You gain: The set-up cost is paid once. You pay: The server holds memory for each open connection. Choose it for: Many requests close together.
- *Retry at once on a failure.* You gain: A short blip is hidden from the user. You pay: A struggling server gets more load and may fall over. Choose it for: Nothing; wait first.

### F4.6 Common mistakes: Four ways to misread a reply

- *Retrying a 404.* The symptom is a client that sends the same wrong address again and again. The fix is to treat every 4xx code except 429 as "fix the request".
- *Retrying a 429 or 503 at once.* The symptom is a flood of requests that makes the overload worse. The fix is to wait for `Retry-After`, or, when it is missing, to wait a little longer after each failure.
- *Reading the body without the status.* The symptom is an app that tries to read a balance from an error message. The fix is to check the status code first.
- *Putting money in a JSON number with a decimal point.* The symptom is a balance that shows 1199.9999. The fix is to send whole numbers in minor units and name the field to say so.

### F4.7 The lab: Run a local server and read four raw exchanges

*Goal.* Start a small web server and a client on your own machine, print each raw request and reply, and provoke a 404, a 429 and a 503 on purpose.

*Setup.* Python 3.11 or later, no extra packages, no internet. The code is `labs/f04_internet/exchange.py`. The server listens only on `127.0.0.1`, and the operating system picks a free port, so the lab never touches a real network and never clashes with another program.

*Steps.*

1. Run `python -m labs.f04_internet.exchange`. It prints four exchanges.
2. Find the method and the path in the first line of each request.
3. Find the status line of each reply. Match each code to Table F4.1.
4. Find the `Retry-After` header in the 429 and the 503 replies. Note the two values.
5. Read the body of each reply. Find the one that has a balance in it.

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

The 429 reply carries `Retry-After: 30` and the 503 reply carries `Retry-After: 60`. The program prints each full request and reply too, and the text is the same on every run.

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

5. A client calls a service that answers 503 twice, then 200. It waits 1 second, then 2 seconds. How long does it wait in all, and what would it wait for a fourth failure if the wait doubles each time?
6. Using Table F3.1, a first visit needs one lookup, one connection round trip and one handshake round trip on a link that takes 500,000 nanoseconds for each. Estimate the set-up time before the request is sent, in milliseconds.

The answers are in `labs/f04_internet/ANSWERS.md`. Each states the answer, then the common wrong answer and why it is wrong.

### F4.9 Design record: A retry rule for each status code

The artefact is a **decision record** (template in Appendix A), here in its smallest form: a rule for what the school's app does with each reply. Table F4.2 states the choice and the reason.

**Table F4.2.** Retry rule for the fee-balance app

| Status | Decision | Reason | Revisit when |
| --- | --- | --- | --- |
| 200 | Show the balance | The request worked | Never |
| 404 | Show "student not found"; do not retry | The address is wrong, and waiting cannot fix it | The address scheme changes |
| 429 | Wait `Retry-After` seconds, then retry once | The server asked us to slow down | The server's limit changes |
| 503 | Retry after `Retry-After` seconds, doubling the wait up to three tries | The server is down and may return | Outages last longer than one minute |

Now do the same for your own system.

### F4.10 Notes for practitioners: Timeouts, retries and certificates in production

Skippable on a first reading.

*Production realities.* Real requests also fail with no status code at all: the name does not resolve, the connection is refused or the reply never comes. Set a timeout on every call, because a call with no timeout can wait for ever. Certificates for TLS expire, and an expired certificate stops every client at once. Many clients retrying together after an outage can knock the server down again, so add a small random delay to each wait.

*Review checklist.*

- Does every outgoing call have a timeout?
- Does the client treat 4xx and 5xx codes differently?
- Does it honour `Retry-After`?
- Is the number of retries limited?
- Is any money sent as a decimal fraction rather than a whole number in minor units?
- Does anyone watch the expiry date of each certificate?

*Failure stories.* No sourced failure story is cited here yet. The unclear "Something went wrong" screen is a teaching case. Chapter 5 on rate limiting and Chapter 11 on fault tolerance cite sourced cases.

*Further reading.* Chapter 5 on rate limiting, Chapter 6 on API design and Chapter 23 on proxies.

### F4.11 Summary: Know the four steps and read the code before you retry

- A request goes through a name lookup, a connection and a handshake before any data moves.
- An IP address picks a machine and a port picks a program on it.
- A request and a reply are plain text: start line, headers, a blank line and a body.
- The first digit of a status code says who must act: 4 means fix the request, 5 means wait.
- Honour `Retry-After` and never retry a 404 unchanged.

Further reading: Chapter 5 on rate limiting and Chapter 6 on API design.

## Chapter F5: Data and databases

*Needs: Chapter F1 (a system has parts and flows); Chapter F4 (a client asks a server). You will meet: table, row, column, primary key, foreign key, SQL, query, join, transaction, minor unit. Time: about 2 hours to read, 1 hour for the lab.*

### F5.1 The problem: A savings group cannot say who has paid the least

A chama is a savings group. Five members each put money in every week. The treasurer keeps a paper ledger, a page for each member and a line for each deposit. At the end of the month, the group asks who has paid the least. The treasurer adds up five pages by hand and makes a mistake on the third.

A computer does that sum in an instant, if the data is stored in a form that it can search. A second problem is worse. When a member moves money to another member, the treasurer writes a line on one page and a line on another. If the treasurer is called away between the two lines, the ledger is wrong: money has left one page and not reached the other.

This chapter answers two questions. How do you store data so that questions about it have exact answers? And how do you stop a two-line change from being left half done?

### F5.2 Learning goals: Describe the tables, ask questions in SQL and keep money whole

By the end of this chapter you will be able to:

- describe a table, a row, a column and a key;
- write SELECT, INSERT, UPDATE and JOIN statements against a small SQLite database;
- explain a transaction and say what goes wrong without one;
- say why money is stored as whole numbers in minor units and never as a decimal fraction.

### F5.3 Core ideas: Tables hold rows, keys join them and a transaction keeps changes whole

**Database table.** A set of records of one kind, laid out as a grid. The savings group has a table of members and a table of deposits. The paper ledger had one page for each member. The database holds all the pages in two grids.

**Row.** One record in a table: one member, or one deposit.

**Column.** One named kind of fact that every row holds, such as `name` or `amount_minor`. A table is rows going down and columns going across.

**Primary key.** A column whose value is different in every row, so that it names one row and no other. The members table gives each member an `id`. Names can repeat in the world, and ids cannot.

**Foreign key.** A column that holds the primary key of a row in another table. Each deposit has a `member_id` that points to one member. The deposit does not repeat the member's name. It points to it. Figure F5.1 shows the two tables and the pointer between them.

*Diagram: members table and deposits table with an arrow from member_id to id (entity diagram · shows how one table refers to another)*

**SQL.** The Structured Query Language, the language that nearly every database speaks. You describe the result that you want and the database works out how to get it. The four statements to learn first are `SELECT` to read, `INSERT` to add a row, `UPDATE` to change a row and `DELETE` to remove one.

**Query.** One question put to a database in SQL. This query counts the members:

```
select count(*) from members
```

This one finds how much each member has paid, smallest first:

```
select m.name, sum(d.amount_minor) from members m join deposits d on d.member_id = m.id group by m.name order by 2
```

**Join.** A query step that pairs each row of one table with the matching rows of another, by comparing a foreign key with a primary key. The second query above joins members to deposits so that a name can sit beside its amounts. Without the join the deposits would show only `member_id` numbers.

**Transaction.** A group of changes that the database treats as one: either every change happens or none does. To move 1,000 from amina to juma, the database subtracts 1,000 from amina and adds 1,000 to juma. If a power cut or an error falls between the two, a transaction undoes the first change. This is called a rollback. Without a transaction the money would leave amina and never reach juma. Figure F5.2 shows the same transfer with and without a transaction. Chapter 4 defines transactions in full, with the four properties that make them safe.

*Diagram: the same transfer in two panels, a crash between the two updates with no transaction and with one (before and after diagram · shows what is left behind if the system fails halfway)*

**Minor unit.** The smallest whole piece of a currency, such as the cent or the shilling. The book stores every amount of money as a whole number of minor units. An amount of 1,200.00 is stored as 120000 if the minor unit is one hundredth. A decimal fraction cannot hold every amount exactly, because a computer stores it in binary. In a fraction, 0.1 plus 0.2 does not equal 0.3 exactly, and tiny errors add up in a ledger. Whole numbers have no such error.

### F5.4 Worked example: Six questions about five members

The group has five members and four weeks of deposits. Every amount is in minor units. The table of deposits holds twenty rows, and a member who missed a week has a deposit of 0.

You will find the six questions, the query that asks each one and its result in Table F5.1. The lab runs every query against the same fixed data, so you can check each by hand.

**Table F5.1.** Result of the savings-group queries

| Question | What the query does | Result |
| --- | --- | --- |
| How many members are there? | Counts the rows in `members` | 5 |
| What did the group collect in total? | Sums every `amount_minor` | 270000 |
| Who has paid least in total? | Joins, sums for each member, sorts | okello, 20000 |
| Who missed a week? | Joins and keeps deposits of 0 | juma, neema |
| What was the total of week 4? | Sums the deposits where `week` is 4 | 55000 |
| Who paid more than 70,000, largest first? | Joins, sums, filters and sorts | zawadi 100000, amina 80000 |

Check one by hand. Okello paid 5,000 in each of four weeks, which is 20,000 in all, and nobody else paid less. Zawadi paid 30,000, 25,000, 20,000 and 25,000, which is 100,000.

Now the transfers. The lab tries two that must fail. The first moves more than amina has, and a rule on the `accounts` table, that a balance cannot go below zero, refuses it. The second moves 1,000 and then simulates a power cut after the first update. Both are rolled back. The balances afterwards are the balances before. A third transfer of 1,000, which is allowed, takes amina from 80000 to 79000 and juma from 25000 to 26000.

### F5.5 Trade-offs: A database buys correct answers and costs a little effort

- *Store data in a database.* You gain: Exact answers to new questions, and safe changes. You pay: You must plan tables and learn SQL. Choose it for: Data that people will ask many questions about.
- *Store data in a spreadsheet or a file.* You gain: Nothing to set up. You pay: Two people editing at once can overwrite each other, and a crash can lose the file. Choose it for: Small, single-user lists.
- *Split data into many linked tables.* You gain: Each fact is written once, so it cannot disagree with itself. You pay: Queries need joins. Choose it for: Data with a clear owner for each fact.
- *Keep everything in one wide table.* You gain: No joins. You pay: The same fact repeats on many rows and drifts apart. Choose it for: A quick report that you will throw away.
- *Use a transaction for every multi-step change.* You gain: No half-finished work. You pay: A little time to hold the change open. Choose it for: Any change of more than one row that must stay in step, especially money.

### F5.6 Common mistakes: Five ways to damage your data

- *Storing money as a decimal fraction.* The symptom is a total that is off by a tiny amount. The fix is to store whole numbers in minor units.
- *Making two changes with no transaction.* The symptom is money that leaves one account and never arrives. The fix is to wrap both changes in a transaction.
- *Using a name as the key.* The symptom is two members who share a name and a total that mixes them. The fix is to use a numeric `id` as the primary key.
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

*Results to expect.* The program prints the answers in Table F5.1, then this:

```
Transfer (more than she has) failed: refused: CHECK constraint failed: balance_minor >= 0
Transfer (power cut after debit) failed: rolled back: power cut between the two lines
Balances after the failed transfers: {'amina': 80000, 'juma': 25000, 'neema': 45000, 'okello': 20000, 'zawadi': 100000} (unchanged)
Balances after a good transfer of 1000: {'amina': 79000, 'juma': 26000, 'neema': 45000, 'okello': 20000, 'zawadi': 100000}
```

*Check your work.* You have finished the lab when you can answer yes to each:

- [ ] I can write the query that counts the members.
- [ ] I can say which query uses a join and why it needs one.
- [ ] I can say why the balances did not change after the power cut.
- [ ] I can say why every amount in the lab is a whole number.

### F5.8 Exercises: Recall the words, write a query, break a transfer

*Recall*

1. What is the difference between a primary key and a foreign key?
2. What does a rollback do?
3. Why does the book store 1,200.00 as 120000?

*Apply*

4. Write a query that returns the name of every member, in alphabetical order. Then write one that sums the deposits of week 1.

*Extend*

5. Using the fixed data, work out by hand the total of week 2 and say which member has the largest week 2 deposit.
6. Describe what the ledger would show if the power cut in the second failed transfer had struck without a transaction. Give both balances.

The answers are in `labs/f05_databases/ANSWERS.md`. Each states the answer, then the common wrong answer and why it is wrong.

### F5.9 Design record: A table design for the savings group

The artefact is a **data model** (template in Appendix A), here in its smallest form: one line for each table and what each column is for. Table F5.2 records the design that the lab builds.

**Table F5.2.** Tables of the savings-group database

| Table | Columns | Key | Rule |
| --- | --- | --- | --- |
| `members` | `id`, `name` | `id` is the primary key | Every name is different |
| `deposits` | `id`, `member_id`, `week`, `amount_minor` | `member_id` points to `members.id` | The amount is never negative |
| `accounts` | `member_id`, `balance_minor` | `member_id` is the primary key | The balance is never below zero |

Now do the same for your own data.

### F5.10 Notes for practitioners: Constraints, backups and accented names in production

Skippable on a first reading.

*Production realities.* Let the database enforce the rules, with keys and checks, rather than trusting every program that touches it. A name with an accent, such as "Zoë", is stored as more than one byte per letter, so use a database setting that stores text as UTF-8 (Chapter F3). Real databases are not erased when a program ends, so a backup is a duty, and a restore must be tested before the day you need it. Chapter 12 and Chapter 4 go further.

*Review checklist.*

- Does every table have a primary key?
- Does every link between tables use a foreign key?
- Is every amount of money a whole number in minor units?
- Is every change of more than one row inside a transaction?
- Are query values passed as parameters, never pasted into the text?
- Has a restore from backup been tested?

*Failure stories.* No sourced failure story is cited here yet. The two-line ledger is a teaching case. Chapter 4 and Chapter 81 cite sourced cases of lost and doubled money.

*Further reading.* Chapter 4 on transactions, Chapter 12 on databases and Chapter 22 on indexing.

### F5.11 Summary: Keep each fact once, join by key and change money inside a transaction

- A table holds rows, and each row has the same columns.
- A primary key names one row, and a foreign key points to it.
- A query asks a question, and a join pairs rows from two tables.
- A transaction makes several changes happen together or not at all.
- Store money as whole numbers in minor units.

Further reading: Chapter 4 on transactions and Chapter 12 on databases.

## Chapter F6: Your computer as a workshop

*Needs: nothing from the book. You need a computer and an internet connection once, to install and to clone. You will meet: terminal, path, folder, Python interpreter, Git, repository, commit, virtual environment. Time: about 2 hours to read and set up, 30 minutes for the lab.*

### F6.1 The problem: The code works for the author and fails for you

You follow a book that has a lab. You type the command and see "command not found", or "no such file", or a wall of red text. The code is fine. Your machine is not set up the way the author's was. A workshop with no tools on the hooks and no clear bench cannot make anything.

Most of this trouble comes from four things that can be set right in a short time: where you are in the folders, which version of Python is installed, whether Git is installed and whether you have a clean space for the book's tools. This chapter sets them right, one at a time, and tests each before the next.

This chapter answers two questions. What does your machine need before the labs will run? And how do you know that it has it?

### F6.2 Learning goals: Open a terminal, install the tools and run the check

By the end of this chapter you will be able to:

- open a terminal on Windows, macOS or Linux and move between folders by path;
- install Python and confirm the version;
- clone the repository with Git and say what a commit is;
- create and use a virtual environment;
- run the check script and read its pass or fail line.

### F6.3 Core ideas: A terminal, a folder, a version history and a clean tray

Think of a workshop. The tools hang on hooks, and you reach them through the terminal. The bench is a folder. A notebook records each change, and that is Git. For each job you take a clean tray, and that is the virtual environment.

**Terminal.** A window where you type commands and read the replies, instead of clicking. It is also called the command line or the shell. On Windows, open PowerShell from the Start menu. On macOS, open Terminal from the Utilities folder. On Linux, press Ctrl, Alt and T on most desktops. Every lab in this book starts in a terminal.

**Folder.** A place on the disk that holds files and other folders.

**Path.** The written address of a file or folder, such as `C:\work\systems-design-book` on Windows or `/home/you/systems-design-book` on macOS and Linux. The terminal is always "in" one folder. Commands act on files in that folder unless you give a path. Table F6.1 gives the four jobs you need, written for each system.

**Table F6.1.** Commands for Windows, macOS and Linux side by side

| Job | Windows (PowerShell) | macOS and Linux |
| --- | --- | --- |
| Show where you are | `pwd` | `pwd` |
| List the files here | `dir` | `ls` |
| Move into a folder | `cd folder` | `cd folder` |
| Make a folder | `mkdir folder` | `mkdir folder` |

The paths differ a little: Windows paths use a backslash and a drive letter, and the other systems use a forward slash from a single root. PowerShell accepts the short names `ls` and `pwd` as well.

**Python interpreter.** The program that reads Python code and runs it. The labs need Python 3.10 or newer, and the book is written for 3.11 or later. Download it from the official Python website and, on Windows, tick the box that adds Python to the path. Then open a new terminal and type `python --version`. The reply should name a version, such as `Python 3.12.1`. On macOS and Linux the command may be `python3`.

**Git.** A program that records the history of a folder of files. Check it with `git --version`.

**Repository.** A folder that Git tracks, together with its history. To get the book's code, you clone the repository, which copies the folder and its whole history to your machine.

**Commit.** One saved point in a repository's history, with a message that says what changed. A commit is a page in the notebook: you can always turn back to it.

**Virtual environment.** A private folder of tools for one project, so that its packages do not mix with those of another project. It is the clean tray. You make one with `python -m venv .venv` and switch it on, which is called activating it, so that the terminal uses its copy of Python. On Windows the activation command is `.venv\Scripts\Activate.ps1`. On macOS and Linux it is `source .venv/bin/activate`. The prompt then shows `(.venv)`.

Where each thing sits on the disk is drawn in Figure F6.1: the repository, with its history, holds the files of the book; the working folder is the copy that you edit and run; and the virtual environment sits beside it with the tools.

*Diagram: repository with its history, working folder and virtual environment on one disk (layout diagram · shows where each thing lives on disk)*

### F6.4 Worked example: Set out the tools in order and test each one

Set up the bench in the order of the steps, and test each step before you go on. If a step fails, stop and fix it, because the later steps rest on it.

1. *Open a terminal.* Type `pwd`. The reply is the folder that you are in.
2. *Check Python.* Type `python --version`. If it says `Python 3.10` or newer, go on. If it says an older number, or "not found", install Python and open a new terminal.
3. *Check Git.* Type `git --version`. If it is missing, install Git and open a new terminal.
4. *Clone the repository.* Type `git clone` and the address of the book's repository, then `cd` into the new folder.
5. *Make and activate the environment.* Type `python -m venv .venv` and then the activation command for your system.
6. *Run the check script.* Type `python -m labs.f06_workshop.check --here`. It reports each step as `ok` or `FAIL` and names the first one that failed, with the fix.

The order matters. If you are in the wrong folder, the check script cannot find the book's files. If Python is too old, the labs fail in odd ways. A missing environment does no harm to a first lab, but it mixes tools between projects, so the check asks for it.

### F6.5 Trade-offs: A tidy set-up costs time now and saves it later

- *Use a virtual environment for each project.* You gain: Projects cannot break each other. You pay: One extra command and one folder. Choose it for: Every project.
- *Install packages system-wide.* You gain: Nothing to activate. You pay: Two projects that need different versions of one package clash. Choose it for: Nothing that you plan to keep.
- *Use Git for every project.* You gain: You can undo a change and see who changed what. You pay: A few commands to learn. Choose it for: Every project, even a solo one.
- *Copy a folder as a backup.* You gain: No new tool. You pay: Many copies with no clear order, and no record of what changed. Choose it for: A one-off task only.
- *Type commands in a terminal.* You gain: The same steps on every machine and in every book. You pay: The first week feels slow. Choose it for: All labs in this book.

### F6.6 Common mistakes: Five set-up faults and their fixes

- *Running a command in the wrong folder.* The symptom is "no such file" or a missing module. The fix is to run `pwd`, then `cd` to the repository folder.
- *Installing Python but not opening a new terminal.* The symptom is "command not found" straight after the install. The fix is to close the terminal and open a new one.
- *Using an old Python.* The symptom is a syntax error in code that is correct. The fix is to install 3.10 or newer and check the version.
- *Forgetting to activate the environment.* The symptom is a missing package that you installed a minute ago. The fix is to activate and look for `(.venv)` at the prompt.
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
  FAIL environment: virtual environment active
FAIL at step 'python': install Python 3.10 or newer and open a new terminal
```

Your own run prints the versions that your machine has. The script names only the first failure, so fix it and run it again to find the next.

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
6. Write the six commands that take a new machine from nothing to a passing check, for your own system.

The answers are in `labs/f06_workshop/ANSWERS.md`. Each states the answer, then the common wrong answer and why it is wrong.

### F6.9 Design record: A set-up record for one machine

The artefact is a **runbook** (template in Appendix A), here in its smallest form: a record of what the machine has, so that you or a helper can rebuild it. Table F6.2 shows the form, filled in with the check script's good example.

**Table F6.2.** Set-up record for one machine

| Item | Value | How it was checked |
| --- | --- | --- |
| Folder | The repository folder | `pwd` and the check script, step "folder" |
| Python | 3.12.1 | `python --version`, minimum 3.10 |
| Git | 2.43.0 | `git --version` |
| Environment | `.venv`, active | The `(.venv)` prompt and the check script |

Now do the same for your own machine.

### F6.10 Notes for practitioners: Reproducible set-ups in production

Skippable on a first reading.

*Production realities.* Teams write the set-up down so that a new person can reach a working machine in an hour, and they test that record by following it on a clean machine. They pin the versions of Python and of each package, so that the same code gives the same result everywhere. A virtual environment is the first step. Containers, which you will meet in Chapter 29, go further.

*Review checklist.*

- Is the required Python version written down and checked?
- Are the package versions pinned in a file?
- Is the environment folder excluded from Git?
- Can a new machine reach a passing check by following the written steps alone?
- Is every secret kept out of the repository?

*Failure stories.* No sourced failure story is cited here yet. The "works on my machine" fault is a teaching case. Chapter 83 on operations cites sourced cases.

*Further reading.* Chapter F9 on running the labs, Chapter 29 on serverless and containers and Chapter 83 on operations.

### F6.11 Summary: Set up in order and test each step

- The terminal is where you type commands, and the path says where you are.
- The labs need Python 3.10 or newer.
- Git records every change as a commit in a repository.
- A virtual environment keeps one project's tools apart from another's.
- The check script names the first step that fails and gives the fix.

Further reading: Chapter F7 on reading Python and Chapter F9 on running the labs.
