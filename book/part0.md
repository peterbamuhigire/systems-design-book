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
